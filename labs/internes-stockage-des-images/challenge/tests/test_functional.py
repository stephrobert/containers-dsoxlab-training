"""Tests fonctionnels du lab internes-stockage-des-images : quatre contrôles de poids égal.

CE QUE CE LAB PROUVE. Qu'on sait trouver ce qui remplit le disque quand aucun
volume n'est en cause : la couche d'écriture d'un conteneur. Trois conteneurs
tournent. Le setup a fait écrire à l'un d'eux, tiré au sort, un vrai fichier
de 14 à 30 Mio, à un chemin tiré au sort. Un autre porte un leurre : un
fichier creux de 1 Go, le plus gros pour `ls -l`, qui n'occupe presque aucun
bloc. L'apprenant doit peser les couches, situer le fichier, relever le poids
AVANT d'agir, puis rendre la place sans recréer le conteneur.

MESURÉ AVANT D'ÊTRE ÉCRIT, sur docker.lab (Docker 29.9.2, magasin containerd)
le 2026-12-02 : un fichier creux de 1 Go ne compte pas dans `SizeRw` (4096
octets avant et après) ; 20 Mio écrits par `dd` donnent 20975616.

LE RELEVÉ EST PRIVÉ. Le setup y écrit le coupable, le chemin, la taille et les
trois identifiants, en 0600. `lab_host()` ouvre la machine avec `sudo=true` :
les contrôles le lisent, l'apprenant non.
"""

from __future__ import annotations

import pytest

from conftest import lab_host, message

CONTENEURS = ("collecteur", "indexeur", "archiveur")
REPONSES = "/opt/lab-stockage/reponses.txt"
RELEVE = "/var/lib/dsoxlab/internes-stockage-des-images/releve"
MIO = 1048576

# L'hôte du `meta.yml`, et le même que `runtime.targets[].host` du lab.yaml.
TARGET_HOST = "docker.lab"


@pytest.fixture(scope="module")
def host():
    """La machine du lab, et surtout PAS le poste de travail.

    Sans cette fixture, pytest-testinfra en fournit une par défaut dont le
    backend est `local` : les tests tourneraient sur la machine de celui qui
    les lance, et rendraient un verdict sur le mauvais système.
    """
    return lab_host(TARGET_HOST)


def _paires(texte: str) -> dict[str, str]:
    """Des lignes `clé=valeur`, réduites à leurs paires.

    Tolérant sur la forme (espaces, lignes vides, commentaires, casse de la
    clé), strict sur le fond.
    """
    paires = {}
    for brute in texte.splitlines():
        ligne = brute.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, _, valeur = ligne.partition("=")
        paires[cle.strip().lower()] = valeur.strip()
    return paires


@pytest.fixture(scope="module")
def releve(host) -> dict[str, str]:
    """Ce que le setup a tiré au sort, et les identifiants de départ."""
    res = host.run("cat %s", RELEVE)
    if res.rc != 0:
        pytest.fail(message(
            en="the record written by the setup is missing. Replay the lab "
               "with `dsoxlab reset`.",
            fr="le relevé posé par le setup est absent. Rejouez le lab avec "
               "`dsoxlab reset`.",
        ))
    return _paires(res.stdout)


@pytest.fixture(scope="module")
def reponses(host) -> dict[str, str]:
    """Le formulaire de l'apprenant."""
    f = host.file(REPONSES)
    if not f.exists:
        pytest.fail(message(
            en=f"{REPONSES} is missing. The mission asks for three lines in "
               "it: coupable=, fichier= and taille=.",
            fr=f"{REPONSES} est absent. La mission demande d'y écrire trois "
               "lignes : coupable=, fichier= et taille=.",
        ))
    return _paires(f.content_string)


def test_la_reponse_nomme_le_coupable(reponses, releve) -> None:
    """Le conteneur dont la couche pèse vraiment, pas celui qui paraît gros.

    Le leurre est un fichier creux : `ls -l` le donne à 1 Go, alors que sa
    couche ne pèse presque rien. Seule une pesée de la couche tranche.
    """
    donne = reponses.get("coupable", "")
    assert donne, message(
        en="the line coupable= is empty. Name the container whose write layer "
           "weighs the most.",
        fr="la ligne coupable= est vide. Nommez le conteneur dont la couche "
           "d'écriture pèse le plus.",
    )
    assert donne == releve["coupable"], message(
        en=f"`{donne}` is not the container filling the disk.\n"
           "An apparent size is not a weight: a sparse file shows a large size "
           "and occupies almost no block. Weigh each container's write layer.",
        fr=f"`{donne}` n'est pas le conteneur qui remplit le disque.\n"
           "Une taille apparente n'est pas un poids : un fichier creux affiche "
           "une grande taille et n'occupe presque aucun bloc. Pesez la couche "
           "d'écriture de chaque conteneur.",
    )


def test_la_reponse_situe_le_fichier(reponses, releve) -> None:
    """Le chemin du fichier en cause, vu du conteneur."""
    donne = reponses.get("fichier", "").rstrip("/")
    assert donne, message(
        en="the line fichier= is empty. Give the absolute path, as seen from "
           "the container, of the file that fills its layer.",
        fr="la ligne fichier= est vide. Donnez le chemin absolu, vu du "
           "conteneur, du fichier qui remplit sa couche.",
    )
    assert donne == releve["fichier"], message(
        en=f"`{donne}` is not the file that fills the culprit's layer.\n"
           "The write layer only holds what the container changed: list it, "
           "and the path inside it is the path inside the container.",
        fr=f"`{donne}` n'est pas le fichier qui remplit la couche du "
           "coupable.\n"
           "La couche d'écriture ne contient que ce que le conteneur a "
           "modifié : listez-la, et le chemin qui s'y lit est le chemin dans "
           "le conteneur.",
    )


def test_la_reponse_donne_le_poids_releve_avant_d_agir(reponses, releve) -> None:
    """Le poids de la couche du coupable, en Mio, à une unité près."""
    donne = reponses.get("taille", "").lower().removesuffix("mio").strip()
    assert donne, message(
        en="the line taille= is empty. Give the weight of the culprit's write "
           "layer, in MiB, rounded.",
        fr="la ligne taille= est vide. Donnez le poids de la couche "
           "d'écriture du coupable, en Mio, arrondi.",
    )
    try:
        valeur = float(donne.replace(",", "."))
    except ValueError:
        pytest.fail(message(
            en=f"taille={donne} is not a number. Expected: a number of MiB.",
            fr=f"taille={donne} n'est pas un nombre. Attendu : un nombre de "
               "Mio.",
        ))
    attendu = int(releve["taille"])
    assert abs(valeur - attendu) <= 1, message(
        en=f"taille={donne} is not the weight of the culprit's layer.\n"
           "`SizeRw` gives it in bytes; 1 MiB is 1048576 bytes. It has to be "
           "read before freeing the space: afterwards it no longer says "
           "anything.",
        fr=f"taille={donne} n'est pas le poids de la couche du coupable.\n"
           "`SizeRw` le donne en octets ; 1 Mio vaut 1048576 octets. Il se "
           "relève avant de rendre la place : après, il ne dit plus rien.",
    )


def test_la_place_est_rendue_sans_recreer_de_conteneur(host, releve) -> None:
    """La couche du coupable redevient légère, et aucun conteneur n'a été recréé.

    Supprimer ou recréer le conteneur rendrait aussi la place, en perdant tout
    ce qu'il porte. Les identifiants relevés au setup l'interdisent.
    """
    for nom in CONTENEURS:
        res = host.run(
            "docker container inspect %s --format %s", nom,
            "{{.Id}} {{.State.Status}}",
        )
        ident, etat = (res.stdout.split() + ["", ""])[:2]
        assert res.rc == 0 and ident == releve.get(f"id_{nom}"), message(
            en=f"container `{nom}` is gone or has been recreated. The space "
               "has to be freed inside the running container, without "
               "removing it. Replay the lab with `dsoxlab reset`.",
            fr=f"le conteneur `{nom}` a disparu ou a été recréé. La place se "
               "rend dans le conteneur qui tourne, sans le supprimer. Rejouez "
               "le lab avec `dsoxlab reset`.",
        )
        assert etat == "running", message(
            en=f"container `{nom}` is `{etat}`, not `running`.",
            fr=f"le conteneur `{nom}` est `{etat}`, pas `running`.",
        )
    coupable = releve["coupable"]
    poids = host.run(
        "docker container inspect --size %s --format %s", coupable, "{{.SizeRw}}"
    ).stdout.strip()
    assert poids.isdigit() and int(poids) < MIO, message(
        en=f"the write layer of the culprit still weighs {poids} bytes.\n"
           "Remove the file that fills it, from inside the container.",
        fr=f"la couche d'écriture du coupable pèse encore {poids} octets.\n"
           "Supprimez le fichier qui la remplit, depuis le conteneur.",
    )
