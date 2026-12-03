"""Tests fonctionnels du lab registry-locale-tls : quatre contrôles de poids égal.

CE QUE CE LAB PROUVE. Qu'un registre servi en TLS par un certificat signé par
une autorité INTERMÉDIAIRE présente la chaîne complète, et que Docker lui fait
confiance par la racine, dans le répertoire propre au registre, sans exception
`insecure-registries`.

UN CONTRÔLE PAR GESTE. Un registre qui ne présente que son certificat passe
chez Docker si l'intermédiaire est déposé dans `certs.d`, et échoue chez tout
client qui ne connaît que la racine : le premier contrôle le refuse, le
troisième aussi. Une exception `insecure-registries` fait tirer sans vérifier :
le quatrième le refuse.

LES CONTRÔLES 2 À 4 EXIGENT D'ABORD QUE LE REGISTRE RÉPONDE EN HTTPS, vérifié
avec la racine ET l'intermédiaire (`/root/.lab-registry-tls-pki/ensemble.pem`).
Ils ne récompensent donc pas l'état initial, et ils restent mesurables quand
seule la chaîne manque.
"""

from __future__ import annotations

import json

import pytest

from conftest import lab_host, message

REGISTRY = "registry-tls.lab.test:15443"
CERTS = "/opt/lab-registry-tls/certs"
RACINE = f"{CERTS}/racine.crt"
ENSEMBLE = "/root/.lab-registry-tls-pki/ensemble.pem"
IMAGE = f"{REGISTRY}/catalogue/appli:1.0"
CONFIANCE = f"/etc/docker/certs.d/{REGISTRY}"
MISE_DE_COTE = f"{CONFIANCE}.saved"


@pytest.fixture(scope="module")
def host():
    """L'hôte du lab, joint par SSH à travers l'inventaire de dsoxlab."""
    return lab_host("docker.lab")


def _curl(host, ca: str, url: str):
    return host.run(
        "sudo curl --noproxy '*' --fail --silent --show-error --max-time 8 "
        "--cacert %s %s",
        ca, url,
    )


def _https_servi(host) -> None:
    """Le registre répond en HTTPS, vérifié avec la racine et l'intermédiaire."""
    servi = _curl(host, ENSEMBLE, f"https://{REGISTRY}/v2/")
    assert servi.rc == 0, message(
        en="The registry does not answer over HTTPS under the name "
           f"`{REGISTRY}`, even when the client knows the root and the "
           f"intermediate.\n  curl: {servi.stderr.strip()[-300:]}\n"
           "Set `http.tls` in the config.yml mounted on "
           "/etc/distribution/config.yml, then restart the registry.",
        fr="Le registre ne répond pas en HTTPS sous le nom "
           f"`{REGISTRY}`, même pour un client qui connaît la racine et "
           f"l'intermédiaire.\n  curl : {servi.stderr.strip()[-300:]}\n"
           "Déclarez `http.tls` dans le config.yml monté sur "
           "/etc/distribution/config.yml, puis redémarrez le registre.",
    )


def test_le_registre_presente_la_chaine_complete(host) -> None:
    """Un client qui ne connaît que la racine vérifie le registre.

    LE PIÈGE DU LAB. Le certificat fourni est signé par l'intermédiaire. Un
    registre qui ne présente que lui laisse le client reconstruire la chaîne,
    et un client qui ne connaît que la racine ne le peut pas : curl, comme
    Docker, ne va pas chercher l'intermédiaire ailleurs.
    """
    _https_servi(host)
    strict = _curl(host, RACINE, f"https://{REGISTRY}/v2/")
    assert strict.rc == 0 and json.loads(strict.stdout or "null") == {}, message(
        en="A client that only knows the root CA cannot verify the registry.\n"
           f"  curl: {strict.stderr.strip()[-300:]}\n"
           "The certificate is signed by the intermediate CA: the registry "
           "must present the certificate AND the intermediate, in that order, "
           "in the file `http.tls.certificate` points to.",
        fr="Un client qui ne connaît que la racine ne vérifie pas le registre.\n"
           f"  curl : {strict.stderr.strip()[-300:]}\n"
           "Le certificat est signé par l'intermédiaire : le registre doit "
           "présenter le certificat PUIS l'intermédiaire, dans le fichier que "
           "désigne `http.tls.certificate`.",
    )
    clair = host.run(
        "curl --noproxy '*' --silent --max-time 5 -o /dev/null -w %s %s",
        "%{http_code}", f"http://{REGISTRY}/v2/",
    )
    assert clair.stdout.strip() != "200", message(
        en="The registry still serves its API over plain HTTP.",
        fr="Le registre sert encore son API en HTTP non chiffré.",
    )


def test_docker_tire_le_produit_publie(host) -> None:
    """Le pull passe par TLS et ramène le produit publié avant la bascule.

    LE PRODUIT N'EXISTE QUE DANS LE STOCKAGE DU REGISTRE : le setup a retiré
    la copie locale. Un registre recréé sur un stockage vide ne le sert plus.
    """
    _https_servi(host)
    host.run("docker image rm %s", IMAGE)
    tire = host.run("docker pull %s", IMAGE)
    assert tire.rc == 0, message(
        en=f"Docker cannot pull `{IMAGE}`.\n  {tire.stderr.strip()[-400:]}\n"
           f"Docker reads the CA it trusts for this registry in {CONFIANCE}/.",
        fr=f"Docker ne tire pas `{IMAGE}`.\n  {tire.stderr.strip()[-400:]}\n"
           f"Docker lit l'autorité qu'il accepte pour ce registre dans "
           f"{CONFIANCE}/.",
    )
    etat = json.loads(host.run("sudo cat /root/.lab-registry-tls.json").stdout or "{}")
    identite = host.run("docker image inspect %s --format %s", IMAGE, "{{.Id}}")
    assert identite.stdout.strip() == etat.get("image"), message(
        en="The pulled image is not the product published before the switch "
           "to TLS. The existing storage in /opt/lab-registry-tls/data must be "
           "kept.",
        fr="L'image tirée n'est pas le produit publié avant la bascule en TLS. "
           "Le stockage existant de /opt/lab-registry-tls/data doit être "
           "conservé.",
    )
    produit = host.run("docker run --rm --network none %s", IMAGE)
    assert produit.rc == 0 and produit.stdout == etat.get("release", "") + "\n", message(
        en="The pulled image does not print the expected release without "
           "network.",
        fr="L'image tirée n'affiche pas la release attendue sans réseau.",
    )


def test_docker_fait_confiance_a_la_racine(host) -> None:
    """La racine est déposée dans le répertoire de confiance du registre.

    C'est elle que Docker doit connaître, pas l'intermédiaire : un
    intermédiaire se renouvelle plus souvent que la racine qui le signe, et un
    poste qui ne fait confiance qu'à lui cesse de tirer au renouvellement.
    """
    _https_servi(host)
    trouve = host.run(
        "sudo sh -c %s",
        f"for f in '{CONFIANCE}'/*.crt; do cmp -s \"$f\" '{RACINE}' && exit 0; done; exit 1",
    )
    assert trouve.rc == 0, message(
        en=f"No `.crt` file in {CONFIANCE}/ is the root CA {RACINE}.\n"
           "Docker only reads `.crt` files there as authorities, and the "
           "directory name carries the port.",
        fr=f"Aucun fichier `.crt` de {CONFIANCE}/ n'est la racine {RACINE}.\n"
           "Docker n'y lit comme autorités que les fichiers `.crt`, et le nom "
           "du répertoire porte le port.",
    )


def test_sans_sa_confiance_docker_refuse_le_registre(host) -> None:
    """Le pull vérifie réellement le certificat.

    LE CONTRÔLE RETIRE LE RÉPERTOIRE DE CONFIANCE, tire, puis le remet. Sans
    lui, Docker doit refuser le certificat avec une erreur X.509. Un pull qui
    réussit quand même passe par un contournement : une exception
    `insecure-registries`, par nom ou par plage d'adresses, ou un nom résolu
    vers la boucle locale, que Docker traite en non sécurisé par défaut.
    """
    _https_servi(host)
    info = host.run("docker info --format %s", "{{json .RegistryConfig}}")
    config = json.loads(info.stdout or "{}").get("IndexConfigs", {}).get(REGISTRY)
    assert config is None or config.get("Secure") is True, message(
        en=f"Docker treats `{REGISTRY}` as insecure. Remove the exception: "
           "trust is set in certs.d, not by turning verification off.",
        fr=f"Docker traite `{REGISTRY}` comme non sécurisé. Retirez "
           "l'exception : la confiance se règle dans certs.d, pas en coupant "
           "la vérification.",
    )
    assert not host.file(MISE_DE_COTE).exists, message(
        en=f"A previous check was interrupted: put {MISE_DE_COTE} back to "
           f"{CONFIANCE} before checking again.",
        fr=f"Un contrôle précédent a été interrompu : remettez {MISE_DE_COTE} "
           f"en {CONFIANCE} avant de vérifier de nouveau.",
    )
    if not host.file(CONFIANCE).exists:
        pytest.fail(message(
            en=f"{CONFIANCE}/ does not exist: Docker has no CA for this "
               "registry.",
            fr=f"{CONFIANCE}/ n'existe pas : Docker n'a aucune autorité pour "
               "ce registre.",
        ))
    deplace = host.run("sudo mv %s %s", CONFIANCE, MISE_DE_COTE)
    assert deplace.rc == 0, message(
        en=f"Cannot move {CONFIANCE} aside for the check.",
        fr=f"Impossible de mettre {CONFIANCE} de côté pour le contrôle.",
    )
    try:
        host.run("docker image rm %s", IMAGE)
        sans = host.run("docker pull %s", IMAGE)
        assert sans.rc != 0 and "x509" in sans.stderr.lower(), message(
            en="Without its trust directory, Docker still pulls from the "
               "registry, or fails for another reason than the certificate.\n"
               f"  {sans.stderr.strip()[-300:] or 'pull succeeded'}\n"
               "So the pull does not verify the certificate.",
            fr="Sans son répertoire de confiance, Docker tire encore du "
               "registre, ou échoue pour une autre raison que le certificat.\n"
               f"  {sans.stderr.strip()[-300:] or 'pull réussi'}\n"
               "Le pull ne vérifie donc pas le certificat.",
        )
    finally:
        remis = host.run("sudo mv %s %s", MISE_DE_COTE, CONFIANCE)
        assert remis.rc == 0, message(
            en=f"Cannot put {CONFIANCE} back after the check.",
            fr=f"Impossible de remettre {CONFIANCE} après le contrôle.",
        )
