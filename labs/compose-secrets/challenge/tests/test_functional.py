"""Prove two services each receive only their own Compose secret, and a rotation by declaration."""

from __future__ import annotations

import json
import shlex
import time

import pytest

from conftest import lab_host, message

ROOT = "/opt/lab-compose-secret"
PROJECT = "dsoxlab-compose-secrets"
COFFRE = f"{ROOT}/coffre"
IMAGE = "dsoxlab-compose-secret:agent"
CLES = ("sauvegarde", "export", "export-2")


@pytest.fixture
def host():
    return lab_host("docker.lab")


def _compose(host, *args):
    return host.run(shlex.join(["docker", "compose", "-p", PROJECT, "-f", f"{ROOT}/compose.yaml", *args]))


def _empreintes(host):
    return json.loads(host.file("/root/.lab-compose-secret.json").content_string)


def _services(host):
    found = host.run("docker ps -aq --filter %s", f"label=com.docker.compose.project={PROJECT}")
    assert found.rc == 0 and len(found.stdout.split()) == 2, message(
        en="Start exactly sauvegarde and export in project dsoxlab-compose-secrets.",
        fr="Démarrez exactement sauvegarde et export dans le projet dsoxlab-compose-secrets.",
    )
    result = host.run(shlex.join(["docker", "inspect", *found.stdout.split()]))
    assert result.rc == 0, message(
        en="Cannot inspect the project's containers.",
        fr="Impossible d'inspecter les conteneurs du projet.",
    )
    services = {c["Config"]["Labels"].get("com.docker.compose.service"): c for c in json.loads(result.stdout)}
    assert set(services) == {"sauvegarde", "export"} and all(c["State"]["Running"] for c in services.values()), message(
        en="Both sauvegarde and export must run.",
        fr="Les services sauvegarde et export doivent tous deux être démarrés.",
    )
    image = host.run("docker image inspect %s", IMAGE)
    assert image.rc == 0, message(
        en=f"Keep the supplied image {IMAGE}.",
        fr=f"Gardez l'image fournie {IMAGE}.",
    )
    original = json.loads(image.stdout)[0]
    for nom, conteneur in services.items():
        assert conteneur["Image"] == original["Id"] and all(
            # Docker 29 OMET les cles vides de `Config` dans `docker image inspect` :
            # on compare par `.get`, une surcharge reste un ecart.
            conteneur["Config"].get(cle) == original["Config"].get(cle) for cle in ("Cmd", "Entrypoint")
        ), message(
            en=f"Run {nom} from the supplied image and command, without replacing them.",
            fr=f"Lancez {nom} avec l'image et la commande fournies, sans les remplacer.",
        )
    return services


def _empreinte_lue(host, conteneur):
    for _ in range(20):
        result = host.run("docker exec %s cat /tmp/fingerprint", conteneur["Id"])
        if result.rc == 0:
            return result.stdout.strip()
        time.sleep(0.1)
    pytest.fail(message(
        en="The agent wrote no fingerprint: it found no key at /run/secrets/cle when it started.",
        fr="L'agent n'a écrit aucune empreinte : il n'a trouvé aucune clé dans /run/secrets/cle à son démarrage.",
    ))


def _consomme(host, services, nom, cle):
    attendue = _empreintes(host)[cle]
    assert _empreinte_lue(host, services[nom]) == attendue, message(
        en=f"{nom} must read coffre/{cle}.txt at /run/secrets/cle when it starts.",
        fr=f"{nom} doit lire coffre/{cle}.txt dans /run/secrets/cle à son démarrage.",
    )


def _absente(host, commande, ou):
    """Aucune des trois clés dans la sortie de `commande`, sans jamais l'afficher."""
    for cle in CLES:
        # La commande est passée entière au shell distant : un `%s` de testinfra
        # la quoterait en un seul mot. Le motif vient du fichier (`-f`), donc
        # la valeur de la clé ne passe jamais sur une ligne de commande.
        trouve = host.run(f"{commande} 2>&1 | grep -a -q -F -f {shlex.quote(f'{COFFRE}/{cle}.txt')}")
        assert trouve.rc == 1, message(
            en=f"The key coffre/{cle}.txt can be read in {ou}.",
            fr=f"La clé coffre/{cle}.txt se lit dans {ou}.",
        )


def test_chaque_service_ne_voit_que_sa_propre_cle(host):
    services = _services(host)
    for nom, conteneur in services.items():
        montages = conteneur["Mounts"]
        assert len(montages) == 1 and montages[0]["Destination"] == "/run/secrets/cle" and not montages[0]["RW"], message(
            en=f"{nom} must have one mount only, its key, read-only at /run/secrets/cle.",
            fr=f"{nom} ne doit avoir qu'un montage, sa clé, en lecture seule dans /run/secrets/cle.",
        )
        listing = host.run("docker exec %s ls -A /run/secrets", conteneur["Id"])
        assert listing.rc == 0 and listing.stdout.split() == ["cle"], message(
            en=f"/run/secrets in {nom} must hold its own key only, named cle: {listing.stdout.split()}",
            fr=f"/run/secrets dans {nom} ne doit contenir que sa propre clé, nommée cle : {listing.stdout.split()}",
        )
    sources = {nom: c["Mounts"][0]["Source"] for nom, c in services.items()}
    assert sources["sauvegarde"] != sources["export"], message(
        en="sauvegarde and export must not receive the same key.",
        fr="sauvegarde et export ne doivent pas recevoir la même clé.",
    )


def test_sauvegarde_consomme_sa_cle(host):
    _consomme(host, _services(host), "sauvegarde", "sauvegarde")


def test_export_consomme_la_cle_suivante(host):
    _consomme(host, _services(host), "export", "export-2")


def test_l_ancienne_cle_d_export_reste_intacte(host):
    _services(host)
    actuelle = host.run("sha256sum %s", f"{COFFRE}/export.txt")
    assert actuelle.rc == 0 and actuelle.stdout.split()[0] == _empreintes(host)["export"], message(
        en="Keep coffre/export.txt unchanged: it is the way back if the new key fails.",
        fr="Gardez coffre/export.txt intact : c'est le retour arrière si la nouvelle clé échoue.",
    )
    config = _compose(host, "config", "--format", "json")
    assert config.rc == 0, message(
        en=f"Compose must resolve the declaration: {config.stderr[-400:]}",
        fr=f"Compose doit résoudre la déclaration : {config.stderr[-400:]}",
    )
    fichiers = {s.get("file", "") for s in (json.loads(config.stdout).get("secrets") or {}).values()}
    assert f"{COFFRE}/export-2.txt" in fichiers and f"{COFFRE}/export.txt" not in fichiers, message(
        en="Switch the export secret to coffre/export-2.txt in the declaration, instead of rewriting a file.",
        fr="Faites pointer le secret d'export sur coffre/export-2.txt dans la déclaration, au lieu de réécrire un fichier.",
    )


def test_aucune_cle_ne_fuit(host):
    services = _services(host)
    ids = " ".join(shlex.quote(c["Id"]) for c in services.values())
    _absente(host, f"docker inspect {ids}", "the containers' metadata / les métadonnées des conteneurs")
    _absente(host, f"docker compose -p {PROJECT} -f {ROOT}/compose.yaml config", "the rendered configuration / la configuration rendue")
    for nom, conteneur in services.items():
        _absente(host, f"docker logs {shlex.quote(conteneur['Id'])}", f"the logs of {nom} / les journaux de {nom}")
        _absente(host, f"docker export {shlex.quote(conteneur['Id'])}", f"the filesystem of {nom} / le système de fichiers de {nom}")


def test_la_declaration_recree_les_deux_services(host):
    avant = _services(host)
    recree = _compose(host, "up", "-d", "--force-recreate", "--no-build", "--pull", "never")
    assert recree.rc == 0, message(
        en=f"Compose must recreate both services from the declaration: {recree.stderr[-600:]}",
        fr=f"Compose doit recréer les deux services depuis la déclaration : {recree.stderr[-600:]}",
    )
    apres = _services(host)
    assert all(avant[nom]["Id"] != apres[nom]["Id"] for nom in avant), message(
        en="Both services must be recreated, not left running.",
        fr="Les deux services doivent être recréés, pas laissés en place.",
    )
    _consomme(host, apres, "sauvegarde", "sauvegarde")
    _consomme(host, apres, "export", "export-2")
