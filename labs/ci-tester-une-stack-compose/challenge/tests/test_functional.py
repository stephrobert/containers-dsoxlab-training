"""ci-tester-une-stack-compose : un job de CI qui teste vraiment la stack.

Les contrôles clonent le dépôt de l'apprenant et jouent son ci.sh COMMITÉ sur de
vrais jobs : un commit sain avec une valeur neuve, un test qui échoue, un arbre
modifié, puis deux jobs lancés en même temps sur le même commit. Ils jugent les
codes de retour, ce que le test a observé et ce qui reste sur le moteur, jamais
le texte du script.
"""

from __future__ import annotations

import secrets

import pytest

from conftest import lab_host, message

DEPOT = "/opt/lab-ci-relais/depot"
# En clair dans la commande : host.run quote chaque argument passé en %s, et
# les quatre mots arriveraient à git comme un seul.
GIT_IDENTITE = "git -c user.name=controle -c user.email=controle@lab.invalid"


@pytest.fixture(scope="module")
def host():
    return lab_host("docker.lab")


def _restes(host) -> list[str]:
    """Conteneurs, réseaux et volumes d'un projet Compose relais-ci encore présents."""
    lu = host.run(
        "{ docker ps -a --format 'conteneur {{.Names}} {{.Label \"com.docker.compose.project\"}}'; "
        "docker network ls --format 'réseau {{.Name}} {{.Label \"com.docker.compose.project\"}}'; "
        "docker volume ls --format 'volume {{.Name}} {{.Label \"com.docker.compose.project\"}}'; }"
    )
    return [
        " ".join(ligne.split()[:2])
        for ligne in lu.stdout.splitlines()
        if len(ligne.split()) > 2 and ligne.split()[2].startswith("relais-ci")
    ]


@pytest.fixture(scope="module")
def jobs(host):
    """Joue les cinq jobs dans des clones isolés, puis rend codes et journaux."""
    present = host.run("git -C %s rev-parse HEAD", DEPOT)
    assert present.rc == 0, message(
        en=f"{DEPOT} is no longer a Git repository: run `dsoxlab reset` on this lab.",
        fr=f"{DEPOT} n'est plus un dépôt Git : lancez `dsoxlab reset` sur ce lab.",
    )
    restes_avant = _restes(host)
    racine = host.run("mktemp -d /tmp/dsoxlab-ci-relais.XXXXXXXX").stdout.strip()
    assert racine.startswith("/tmp/dsoxlab-ci-relais."), message(  # noqa: S108 -- VM du lab
        en="Cannot create the isolated trial directory.",
        fr="Impossible de créer le répertoire isolé des essais.",
    )
    neuf = "stock-" + secrets.token_hex(6)
    resultats: dict[str, tuple[int, str]] = {}

    def commiter(commande: str, *args: str) -> None:
        r = host.run(commande, *args)
        assert r.rc == 0, message(
            en=f"The test could not prepare its commit: {r.stderr.strip()}",
            fr=f"Le test n'a pas pu préparer son commit : {r.stderr.strip()}",
        )

    def jouer(nom: str) -> None:
        r = host.run("cd %s/%s && ./ci.sh", racine, nom)
        resultats[nom] = (r.rc, (r.stdout + r.stderr).strip())

    try:
        host.run("git clone -q %s %s/sain", DEPOT, racine)
        commiter(
            "cd %s/sain && printf '%%s\\n' %s > stock/valeur.txt && printf '%%s\\n' %s > tests/attendu.txt "
            f"&& {GIT_IDENTITE} commit -qam 'valeur neuve'",
            racine, neuf, neuf,
        )
        jouer("sain")

        host.run("git clone -q %s %s/echec", DEPOT, racine)
        commiter(
            "cd %s/echec && printf 'attendu-different\\n' > tests/attendu.txt "
            f"&& {GIT_IDENTITE} commit -qam 'test casse'",
            racine,
        )
        jouer("echec")

        host.run("git clone -q %s %s/sale", DEPOT, racine)
        host.run("cd %s/sale && printf 'modif-non-commitee\\n' >> stock/valeur.txt", racine)
        jouer("sale")

        host.run("git clone -q %s %s/j1 && git clone -q %s %s/j2", DEPOT, racine, DEPOT, racine)
        simultanes = host.run(
            "cd %s && (cd j1 && ./ci.sh > ../j1.log 2>&1; echo $? > ../j1.rc) & "
            "(cd %s/j2 && ./ci.sh > ../j2.log 2>&1; echo $? > ../j2.rc) & wait; "
            "cat %s/j1.rc %s/j2.rc",
            racine, racine, racine, racine,
        )
        codes = simultanes.stdout.split()
        for i, nom in enumerate(("j1", "j2")):
            journal = host.run("cat %s/%s.log", racine, nom).stdout.strip()
            resultats[nom] = (int(codes[i]) if i < len(codes) else -1, journal)

        yield resultats, neuf, restes_avant, _restes(host)
    finally:
        for nom in ("sain", "echec", "sale", "j1", "j2"):
            court = host.run("git -C %s/%s rev-parse --short=12 HEAD", racine, nom).stdout.strip()
            if court:
                host.run("docker image rm relais:%s", court)
        host.run("rm -rf -- %s", racine)


def test_un_commit_sain_passe_et_teste_sa_valeur(jobs):
    resultats, neuf, _, _ = jobs
    rc, journal = resultats["sain"]
    assert rc == 0, message(
        en=f"On a clean commit, ci.sh returned {rc} instead of 0: " + journal[-500:]
           + ". The test container must only start once the services are healthy.",
        fr=f"Sur un commit sain, ci.sh a rendu {rc} au lieu de 0 : " + journal[-500:]
           + ". Le conteneur de tests ne doit partir qu'une fois les services en bonne santé.",
    )
    assert f"valeur observee : relais:{neuf}" in journal, message(
        en=f"The job passed, but the test did not observe the committed value {neuf!r}: "
           "the job must rebuild the image from the commit it runs on.",
        fr=f"Le job a réussi, mais le test n'a pas observé la valeur commitée {neuf!r} : "
           "le job doit reconstruire l'image depuis le commit sur lequel il tourne.",
    )


def test_un_test_qui_echoue_fait_echouer_le_job(jobs):
    resultats, _, _, _ = jobs
    rc, journal = resultats["echec"]
    assert rc == 1 and "valeur observee" in journal, message(
        en=f"When the expected value differs, the job must run the test and return its "
           f"code, 1. It returned {rc}: " + journal[-400:],
        fr=f"Quand la valeur attendue diffère, le job doit jouer le test et rendre son "
           f"code, 1. Il a rendu {rc} : " + journal[-400:],
    )


def test_un_arbre_modifie_est_refuse(jobs):
    resultats, _, _, _ = jobs
    rc, journal = resultats["sale"]
    assert rc == 2 and "stock/valeur.txt" in journal, message(
        en=f"With an uncommitted change in stock/valeur.txt, the job must stop with code 2 "
           f"before any build, and name the file. It returned {rc}: " + journal[-400:],
        fr=f"Avec une modification non commitée de stock/valeur.txt, le job doit s'arrêter "
           f"avec le code 2 avant tout build, et nommer le fichier. Il a rendu {rc} : "
           + journal[-400:],
    )


def test_deux_jobs_simultanes_passent(jobs):
    resultats, _, _, _ = jobs
    for nom in ("j1", "j2"):
        rc, journal = resultats[nom]
        assert rc == 0, message(
            en=f"Two jobs started at the same time on the same commit: one of them returned "
               f"{rc}. " + journal[-400:] + ". Each run needs its own Compose project name.",
            fr=f"Deux jobs lancés en même temps sur le même commit : l'un d'eux a rendu "
               f"{rc}. " + journal[-400:] + ". Chaque exécution a besoin de son propre nom "
               "de projet Compose.",
        )


def test_rien_ne_reste_apres_les_jobs(jobs):
    _, _, avant, apres = jobs
    assert not avant, message(
        en="Before the trials, objects of a relais-ci project were already on the engine: "
           + ", ".join(avant[:6]) + ". A job must leave nothing behind, even when it fails.",
        fr="Avant les essais, des objets d'un projet relais-ci étaient déjà sur le moteur : "
           + ", ".join(avant[:6]) + ". Un job ne doit rien laisser, même en échec.",
    )
    assert not apres, message(
        en="After the trials, objects of a relais-ci project are left: "
           + ", ".join(apres[:6]) + ". Clean up containers, networks and volumes on every exit.",
        fr="Après les essais, des objets d'un projet relais-ci restent : "
           + ", ".join(apres[:6]) + ". Retirez conteneurs, réseaux et volumes à chaque sortie.",
    )
