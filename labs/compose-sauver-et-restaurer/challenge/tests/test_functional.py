"""Tests fonctionnels du lab de sauvegarde et restauration : cinq contrôles.

LA SITUATION. La stack `herbier` est perdue. Il reste ses sauvegardes de nuit :
deux dumps de la base (lundi, et mardi qui est coupé), les rôles du serveur,
l'archive du volume de planches et celle de la configuration. L'apprenant relève
la stack, lui rend ses données, et sauvegarde la reprise.

CE QUE CE LAB MESURE. Les gestes de la leçon C32 et de son cours : relire un dump
EN ENTIER avant de s'y fier (exercice 3), archiver et restaurer un volume depuis
sa racine (exercice 2), rendre les rôles qu'un `pg_dump` n'emporte pas
(exercice 5), relever une stack depuis sa configuration, puis sauvegarder.

LA PREUVE EST UNE EMPREINTE, PAS UN GESTE. On ne vérifie pas qu'un
`pg_restore` a été tapé : on compare ce que la stack SERT à ce que la sauvegarde
de lundi contenait. Le setup a relevé ces empreintes dans un serveur jetable,
avant de détruire l'herbier.

COMPTER NE SUFFIT PAS. Une table remplie de mauvaises valeurs a le bon nombre de
lignes. L'empreinte agrège donc le CONTENU, ordonné par identifiant, et les
planches sont comparées par `sha256sum`, fichiers cachés compris.
"""
from __future__ import annotations

import json
import shlex

import pytest

from conftest import lab_host, message

ATELIER = "/opt/lab-sauver-restaurer"
NUIT = f"{ATELIER}/nuit"
SAUVEGARDES = f"{ATELIER}/sauvegardes"
ETAT = "/root/.lab-sauver-restaurer.json"
PROJET = "herbier"
SERVICE_BASE = "depot"
SERVICE_WEB = "vitrine"
BASE = "herbier"
UTILISATEUR = "conservateur"
TABLE = "specimens"
ROLE = "lecteur"

# La requête d'empreinte, écrite d'un bloc. Elle est CONSTANTE : aucune valeur
# extérieure n'y entre. `order by id` n'est pas un détail : sans lui, deux bases
# identiques rendraient deux empreintes différentes.
REQUETE_EMPREINTE = (
    "select count(*)||' lignes, md5 '||md5(string_agg("
    "nom||'|'||recolte||'|'||jeton, '|' order by id)) from specimens"
)
REQUETE_DROIT = "select has_table_privilege('lecteur', 'specimens', 'select')"
REQUETE_ROLE = "select count(*) from pg_roles where rolname = 'lecteur'"

# L'image de la base, celle du setup : elle relit les dumps hors de la stack.
POSTGRES = (
    "postgres:18.6-alpine3.24@sha256:"
    "10a5c69a83035ab5239f5620d708520e8b28f5aa1f2b20143e6024532edadfb5"
)

# L'hôte du `meta.yml`, et le même que `runtime.targets[].host` du lab.yaml.
TARGET_HOST = "docker.lab"


@pytest.fixture(scope="module")
def host():
    """La machine du lab, et surtout PAS le poste de travail."""
    return lab_host(TARGET_HOST)


@pytest.fixture(scope="module")
def releve(host) -> dict:
    """Les empreintes de la sauvegarde de lundi, prises par le `run`."""
    lu = host.run("cat %s", ETAT)
    if lu.rc != 0:
        pytest.fail(message(
            en=f"the lab's own measurement is missing from `{ETAT}`. It is "
               "taken during `dsoxlab run`: replay it.",
            fr=f"la mesure que le lab a prise manque dans `{ETAT}`. Elle est "
               "faite pendant `dsoxlab run` : rejouez-le.",
        ))
    return json.loads(lu.stdout)


def _services_debout(host) -> list[str]:
    """Les services en marche du projet `herbier`.

    `{{.Label "..."}}` et non `{{index .Labels "..."}}` : dans `docker ps
    --format`, `.Labels` est une chaîne, pas une table.
    """
    lu = host.run(
        "docker ps --filter %s --format %s",
        f"label=com.docker.compose.project={PROJET}",
        '{{.Label "com.docker.compose.service"}}',
    )
    return sorted(n.strip() for n in lu.stdout.splitlines() if n.strip())


def _psql(host, requete: str) -> str | None:
    """Une valeur nue lue dans la base de la stack, ou None si elle ne répond pas.

    `< /dev/null` : sans lui, `docker compose exec` lit son entrée standard.
    """
    lu = host.run(
        "docker compose -p %s exec -T %s psql -Atq -U %s -d %s -c %s < /dev/null",
        PROJET, SERVICE_BASE, UTILISATEUR, BASE, requete,
    )
    return lu.stdout.strip() if lu.rc == 0 else None


def _exiger_la_base(host) -> None:
    services = _services_debout(host)
    assert SERVICE_BASE in services, message(
        en=f"the `{SERVICE_BASE}` service of the `{PROJET}` stack is not "
           f"running.\n  running: {services or '(none)'}",
        fr=f"le service `{SERVICE_BASE}` de la stack `{PROJET}` ne tourne "
           f"pas.\n  en marche : {services or '(aucun)'}",
    )


def _vitrine(host) -> str | None:
    lu = host.run(
        "docker ps -q --filter %s --filter %s",
        f"label=com.docker.compose.project={PROJET}",
        f"label=com.docker.compose.service={SERVICE_WEB}",
    )
    ids = lu.stdout.split()
    return ids[0] if ids else None


def test_l_herbier_est_releve_et_sert_sur_son_port(host, releve) -> None:
    """La stack `herbier` tourne, ses deux services, et elle répond sur son port.

    Le nom du projet est déclaré dans `compose.yaml` par `name:` : relevée depuis
    l'archive de configuration, la stack s'appelle `herbier` où qu'on l'extraie.
    """
    services = _services_debout(host)
    assert services == [SERVICE_BASE, SERVICE_WEB], message(
        en=f"the `{PROJET}` stack does not run both its services.\n"
           f"  running: {services or '(none)'}\n"
           f"Its configuration is in `{NUIT}/config.tar.gz`.",
        fr=f"la stack `{PROJET}` ne fait pas tourner ses deux services.\n"
           f"  en marche : {services or '(aucun)'}\n"
           f"Sa configuration est dans `{NUIT}/config.tar.gz`.",
    )
    url = f"http://127.0.0.1:{releve['port']}/"
    lu = host.run("curl -fsS --max-time 5 %s", url)
    assert lu.rc == 0, message(
        en=f"`{url}` does not answer: {lu.stderr.strip()[:200]}",
        fr=f"`{url}` ne répond pas : {lu.stderr.strip()[:200]}",
    )


def test_la_base_est_celle_de_la_derniere_sauvegarde_complete(host, releve) -> None:
    """LE CONTRÔLE POUR LEQUEL CE LAB EXISTE.

    Le dump de mardi est le plus récent, et il est coupé. `pg_restore --list` le
    lit sans erreur, parce que la table des matières est au début du fichier.
    Seule une relecture entière le refuse. Restauré, il rend une table vide ou
    incomplète, et personne ne s'en aperçoit tant qu'on ne compare pas.
    """
    _exiger_la_base(host)
    empreinte = _psql(host, REQUETE_EMPREINTE)
    assert empreinte == releve["empreinte_base"], message(
        en=f"the `{TABLE}` table is not the one of the last complete backup.\n"
           f"  expected: {releve['empreinte_base']}\n"
           f"  found   : {empreinte or '(unreadable)'}\n"
           "A dump whose table of contents reads fine can still be cut: "
           "`pg_restore --list` only reads its beginning.",
        fr=f"la table `{TABLE}` n'est pas celle de la dernière sauvegarde "
           "complète.\n"
           f"  attendu : {releve['empreinte_base']}\n"
           f"  trouvé  : {empreinte or '(illisible)'}\n"
           "Un dump dont la table des matières se lit peut être coupé : "
           "`pg_restore --list` n'en lit que le début.",
    )


def test_le_lecteur_garde_son_droit_de_lecture(host) -> None:
    """Le rôle `lecteur` existe, et il lit `specimens`.

    Un rôle appartient au serveur, pas à la base : `pg_dump` ne l'emporte pas.
    Il revient par `roles.sql`, et son droit ne revient que si le rôle existe
    AVANT la restauration du dump. Dans l'autre ordre, `pg_restore` signale
    `role "lecteur" does not exist`, rend les données, et perd le droit.
    """
    _exiger_la_base(host)
    role = _psql(host, REQUETE_ROLE)
    assert role == "1", message(
        en=f"the `{ROLE}` role does not exist on the server.\n"
           "A role belongs to the server, not to the database: no `pg_dump` "
           f"carries it. Look at `{NUIT}/roles.sql`.",
        fr=f"le rôle `{ROLE}` n'existe pas sur le serveur.\n"
           "Un rôle appartient au serveur, pas à la base : aucun `pg_dump` ne "
           f"l'emporte. Voyez `{NUIT}/roles.sql`.",
    )
    droit = _psql(host, REQUETE_DROIT)
    assert droit == "t", message(
        en=f"the `{ROLE}` role exists but cannot read `{TABLE}`.\n"
           "The grant is in the dump, and `pg_restore` can only apply it if the "
           "role already exists when it runs.",
        fr=f"le rôle `{ROLE}` existe mais ne lit pas `{TABLE}`.\n"
           "Le droit est dans le dump, et `pg_restore` ne peut le poser que si "
           "le rôle existe déjà quand il passe.",
    )


def test_toutes_les_planches_sont_rendues_et_servies(host, releve) -> None:
    """Le volume que la vitrine MONTE porte toutes les planches, cachées comprises.

    Lu DANS la vitrine, et non dans un volume qu'on monterait à côté : c'est ce
    que le service sert qui compte. Puis la planche témoin est demandée par le
    port publié, comme un visiteur.
    """
    vitrine = _vitrine(host)
    assert vitrine, message(
        en=f"the `{SERVICE_WEB}` service of the `{PROJET}` stack is not running.",
        fr=f"le service `{SERVICE_WEB}` de la stack `{PROJET}` ne tourne pas.",
    )
    lu = host.run(
        "docker exec %s sh -c %s", vitrine,
        "cd /srv/planches && find . -type f | sort | xargs sha256sum",
    )
    planches = lu.stdout.strip() if lu.rc == 0 else ""
    assert planches == releve["empreinte_planches"], message(
        en="the plates the stack serves are not the archived ones.\n"
           f"  archived:\n{releve['empreinte_planches']}\n"
           f"  served  :\n{planches or '(unreadable)'}\n"
           "Hidden files count too.",
        fr="les planches servies par la stack ne sont pas celles de l'archive.\n"
           f"  archivées :\n{releve['empreinte_planches']}\n"
           f"  servies   :\n{planches or '(illisible)'}\n"
           "Les fichiers cachés comptent aussi.",
    )
    url = f"http://127.0.0.1:{releve['port']}/planche-03.txt"
    page = host.run("curl -fsS --max-time 5 %s", url)
    assert page.rc == 0 and releve["jeton_planche"] in page.stdout, message(
        en=f"`{url}` does not serve the witness plate.\n"
           f"  what came back: {page.stdout.strip()[:200] or '(nothing)'}",
        fr=f"`{url}` ne sert pas la planche témoin.\n"
           f"  ce qui revient : {page.stdout.strip()[:200] or '(rien)'}",
    )


def test_la_reprise_est_sauvegardee_et_se_relit_en_entier(host, releve) -> None:
    """Une sauvegarde NEUVE de la reprise, au format `pg_dump -Fc`, relue en entier.

    Relue dans un conteneur PostgreSQL jetable, hors de la stack, et sans
    réseau : une sauvegarde doit se relire sans le serveur qui l'a produite.
    Une copie d'un dump de nuit n'est pas une sauvegarde de la reprise, et un
    dump d'une base mal restaurée ne porte pas la valeur témoin de lundi.
    """
    fichiers = host.run(
        "find %s -maxdepth 1 -type f", SAUVEGARDES
    ).stdout.split()
    assert fichiers, message(
        en=f"no file in `{SAUVEGARDES}`.",
        fr=f"aucun fichier dans `{SAUVEGARDES}`.",
    )
    fournis = set(releve["sha256_dumps_fournis"])
    refus_en: list[str] = []
    refus_fr: list[str] = []
    for chemin in fichiers:
        empreinte = host.run("sha256sum %s", chemin).stdout.split()[:1]
        if empreinte and empreinte[0] in fournis:
            refus_en.append(f"{chemin}: a copy of a nightly dump")
            refus_fr.append(f"{chemin} : une copie d'un dump de nuit")
            continue
        relire = shlex.join([
            "docker", "run", "--rm", "-i", "--network", "none", "--pull", "never",
            "--entrypoint", "pg_restore", POSTGRES,
        ])
        entier = host.run(f"{relire} -f /dev/null < {shlex.quote(chemin)}")
        if entier.rc != 0:
            refus_en.append(f"{chemin}: {entier.stderr.strip()[:160]}")
            refus_fr.append(f"{chemin} : {entier.stderr.strip()[:160]}")
            continue
        donnees = host.run(f"{relire} -a -t {TABLE} -f - < {shlex.quote(chemin)}")
        if releve["jeton_specimen"] not in donnees.stdout:
            refus_en.append(f"{chemin}: without the data of Monday's backup")
            refus_fr.append(f"{chemin} : sans les données de la sauvegarde de lundi")
            continue
        return
    pytest.fail(message(
        en="no file in the backup directory is a full, readable `pg_dump -Fc` "
           "of the restored stack.\n  " + "\n  ".join(refus_en),
        fr="aucun fichier du répertoire de sauvegarde n'est un `pg_dump -Fc` "
           "complet et relisible de la stack relevée.\n  " + "\n  ".join(refus_fr),
    ))
