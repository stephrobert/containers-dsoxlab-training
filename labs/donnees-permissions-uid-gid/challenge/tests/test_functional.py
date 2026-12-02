"""Tests fonctionnels du lab donnees-permissions-uid-gid : quatre contrôles de poids égal.

CE QUE CE LAB PROUVE. Qu'on sait corriger les droits d'un BIND MOUNT sur des
conteneurs qui tournent, sans les recréer, quand deux écrivains n'ont pas le
même groupe primaire. Le cours et la leçon corrigent un volume nommé depuis un
conteneur jetable : ici, la correction se fait sur l'hôte.

LES TROIS CONTENEURS montent /srv/echanges sur /echanges :
  - `collecte`, 2101:4200 : le groupe commun est son groupe primaire ;
  - `controle`, 2202:2202 + `--group-add 4200` : le groupe commun n'est qu'un
    groupe supplémentaire. Sans setgid sur le répertoire, ses fichiers sortent
    en 2202:2202 ;
  - `visiteur`, 2303:2303 : hors du groupe, le témoin des « autres ».

CHAQUE CONTRÔLE EST ROUGE AVANT LE TRAVAIL. Au départ, le répertoire est en
0:0 755 et le registre en 0:0 644 : aucun écrivain n'écrit, et le répertoire
n'appartient pas au groupe 4200.

LES FAUSSES SOLUTIONS, et le contrôle qui refuse chacune :
  - `chmod 777` ou `2777` : le quatrième (les autres écrivent) ;
  - `chgrp 4200` + `chmod 775` sans setgid : le deuxième (2202:2202) ;
  - `chown 2101` sur le répertoire : le deuxième et le quatrième ;
  - conteneur recréé en root ou avec un autre `--user` : tous, par les
    identifiants relevés ;
  - registre supprimé puis recréé : le troisième, par le jeton relevé.

LES CONTRÔLES ÉCRIVENT POUR MESURER, sans `--user` : c'est l'identité déclarée
du conteneur qui agit. Ils retirent ensuite ce qu'ils ont écrit ; le registre
est ramené à sa taille d'avant par `truncate`, qui garde son inode et ses
droits.

LE RELEVÉ EST PRIVÉ. `lab_host()` ouvre la machine avec `sudo=true` : les
contrôles le lisent, l'apprenant non.
"""

from __future__ import annotations

import pytest

from conftest import lab_host, message

CONTENEURS = ("collecte", "controle", "visiteur")
DEPOT_HOTE = "/srv/echanges"
CHEMIN = "/echanges"
REGISTRE = "registre.log"
GID_COMMUN = 4200
RELEVE = "/var/lib/dsoxlab/donnees-permissions-uid-gid/releve"

# L'hôte du `meta.yml`, et le même que `runtime.targets[].host` du lab.yaml.
TARGET_HOST = "docker.lab"


@pytest.fixture(scope="module")
def host():
    """La machine du lab, et surtout PAS le poste de travail.

    Sans cette fixture, pytest-testinfra en fournit une par défaut dont le
    backend est `local` : les tests tourneraient sur la machine de celui qui
    les lance, rendraient un verdict sur le mauvais système, et pourraient le
    modifier.
    """
    return lab_host(TARGET_HOST)


@pytest.fixture(scope="module")
def releve(host) -> dict[str, str]:
    """Le jeton du registre et les identifiants de départ des conteneurs."""
    res = host.run("cat %s", RELEVE)
    if res.rc != 0:
        pytest.fail(message(
            en="the record written by the setup is missing. Replay the lab "
               "with `dsoxlab reset`.",
            fr="le relevé posé par le setup est absent. Rejouez le lab avec "
               "`dsoxlab reset`.",
        ))
    paires = {}
    for ligne in res.stdout.splitlines():
        cle, _, valeur = ligne.partition("=")
        paires[cle.strip()] = valeur.strip()
    return paires


def _le_meme_tourne(host, releve: dict[str, str], nom: str) -> None:
    """Le préalable de chaque contrôle : le conteneur du setup, toujours debout.

    Recréer un conteneur permettrait de changer son `--user` ou de le passer en
    root : c'est exactement ce que le lab interdit, puisque les droits d'un
    bind mount se corrigent à chaud.
    """
    res = host.run(
        "docker container inspect %s --format %s", nom,
        "{{.Id}} {{.State.Status}}",
    )
    ident, etat = [*res.stdout.split(), "", ""][:2]
    if res.rc != 0 or ident != releve.get(f"id_{nom}"):
        pytest.fail(message(
            en=f"container `{nom}` is gone or has been recreated. The rights of "
               "a bind mount are fixed on the host, while the containers run. "
               "Replay the lab with `dsoxlab reset`.",
            fr=f"le conteneur `{nom}` a disparu ou a été recréé. Les droits "
               "d'un bind mount se corrigent sur l'hôte, pendant que les "
               "conteneurs tournent. Rejouez le lab avec `dsoxlab reset`.",
        ))
    if etat != "running":
        pytest.fail(message(
            en=f"container `{nom}` is `{etat}`, not `running`. Start it again "
               f"with `docker start {nom}`.",
            fr=f"le conteneur `{nom}` est `{etat}`, pas `running`. Relancez-le "
               f"avec `docker start {nom}`.",
        ))


def _cree(host, nom: str, fichier: str) -> tuple[bool, str]:
    """Le conteneur crée-t-il ce fichier, et à qui appartient-il ?"""
    chemin = f"{CHEMIN}/{fichier}"
    essai = host.run("docker exec %s sh -c %s", nom, f"echo epreuve > {chemin}")
    if essai.rc != 0:
        return False, ""
    proprietaire = host.run("stat -c %s %s", "%u:%g", f"{DEPOT_HOTE}/{fichier}")
    host.run("rm -f %s", f"{DEPOT_HOTE}/{fichier}")
    return True, proprietaire.stdout.strip()


def _ajoute(host, nom: str) -> bool:
    """Le conteneur ajoute-t-il une ligne au registre, sans le remplacer ?

    Le registre est ramené à sa taille d'avant : `truncate` garde l'inode et
    les droits, là où une réécriture par `sed -i` les changerait.
    """
    chemin = f"{DEPOT_HOTE}/{REGISTRE}"
    taille = host.run("stat -c %s %s", "%s", chemin).stdout.strip()
    essai = host.run(
        "docker exec %s sh -c %s", nom, f"echo epreuve-{nom} >> {CHEMIN}/{REGISTRE}"
    )
    if essai.rc != 0:
        return False
    if taille.isdigit():
        host.run("truncate -s %s %s", taille, chemin)
    return True


def test_collecte_cree_dans_le_depot(host, releve) -> None:
    """Le premier écrivain, dont le groupe commun est le groupe primaire."""
    _le_meme_tourne(host, releve, "collecte")
    peut, _ = _cree(host, "collecte", ".epreuve-collecte")
    assert peut, message(
        en=f"`collecte` cannot create a file in {CHEMIN}.\n"
           f"{CHEMIN} is the host directory {DEPOT_HOTE}: its rights are "
           "fixed on the host, and the running container sees the change at "
           "once.",
        fr=f"`collecte` ne crée pas de fichier dans {CHEMIN}.\n"
           f"{CHEMIN} est le répertoire {DEPOT_HOTE} de l'hôte : ses droits se "
           "corrigent sur l'hôte, et le conteneur qui tourne voit le "
           "changement aussitôt.",
    )


def test_ce_que_controle_cree_porte_le_groupe_commun(host, releve) -> None:
    """Le second écrivain n'a le groupe commun qu'en groupe supplémentaire.

    Il écrit dès que le groupe 4200 a l'écriture. Mais son fichier porte son
    groupe primaire, 2202, tant que le répertoire n'a pas le bit setgid : un
    fichier que `collecte` ne pourra pas modifier.
    """
    _le_meme_tourne(host, releve, "controle")
    peut, proprietaire = _cree(host, "controle", ".epreuve-controle")
    assert peut, message(
        en=f"`controle` cannot create a file in {CHEMIN}.\n"
           f"It belongs to group {GID_COMMUN} through `--group-add`: the "
           "directory has to give write access to that group.",
        fr=f"`controle` ne crée pas de fichier dans {CHEMIN}.\n"
           f"Il appartient au groupe {GID_COMMUN} par `--group-add` : le "
           "répertoire doit donner l'écriture à ce groupe.",
    )
    assert proprietaire.endswith(f":{GID_COMMUN}"), message(
        en=f"the file created by `controle` belongs to `{proprietaire}`, not "
           f"to group {GID_COMMUN}.\n"
           "Its primary group is 2202: a created file takes it, unless the "
           "directory passes its own group on to the files created in it.",
        fr=f"le fichier créé par `controle` appartient à `{proprietaire}`, pas "
           f"au groupe {GID_COMMUN}.\n"
           "Son groupe primaire est 2202 : un fichier créé le prend, sauf si "
           "le répertoire transmet son propre groupe aux fichiers créés "
           "dedans.",
    )


def test_le_registre_s_edite_en_place(host, releve) -> None:
    """Les deux écrivains ajoutent au registre existant, qui n'a pas été recréé.

    Le mode d'un fichier se corrige comme celui du répertoire. Supprimer le
    registre et en créer un neuf rendrait l'ajout possible, en perdant son
    contenu : la première ligne porte un jeton qui l'interdit.
    """
    for nom in ("collecte", "controle"):
        _le_meme_tourne(host, releve, nom)
    premiere = host.run("head -n 1 %s", f"{DEPOT_HOTE}/{REGISTRE}").stdout.strip()
    assert premiere == f"ouverture {releve.get('jeton', '')}", message(
        en=f"{DEPOT_HOTE}/{REGISTRE} is missing or no longer starts with its "
           "opening line: it has been removed or rewritten, and its content is "
           "lost. Replay the lab with `dsoxlab reset`, then fix the rights of "
           "the existing file.",
        fr=f"{DEPOT_HOTE}/{REGISTRE} est absent ou ne commence plus par sa "
           "ligne d'ouverture : il a été supprimé ou réécrit, et son contenu "
           "est perdu. Rejouez le lab avec `dsoxlab reset`, puis corrigez les "
           "droits du fichier existant.",
    )
    for nom in ("collecte", "controle"):
        assert _ajoute(host, nom), message(
            en=f"`{nom}` cannot add a line to {CHEMIN}/{REGISTRE}.\n"
               "Creating files depends on the directory. Changing an existing "
               "file depends on that file's own owner, group and mode.",
            fr=f"`{nom}` n'ajoute pas de ligne à {CHEMIN}/{REGISTRE}.\n"
               "Créer des fichiers dépend du répertoire. Modifier un fichier "
               "existant dépend du propriétaire, du groupe et du mode de ce "
               "fichier.",
        )


def test_le_depot_nomme_qui_ecrit(host, releve) -> None:
    """Le groupe commun écrit, les autres non.

    `chmod 777` ferait passer les trois contrôles précédents, à un setgid près :
    il marche, et il donne à n'importe quel processus le droit de tout
    réécrire. `visiteur`, hors du groupe, en est le témoin.
    """
    _le_meme_tourne(host, releve, "visiteur")
    res = host.run("stat -c %s %s", "%g %A", DEPOT_HOTE)
    gid, droits = [*res.stdout.split(), "", ""][:2]
    # `%A` rend par exemple `drwxrwsr-x` : l'écriture du groupe est à l'index 5.
    assert gid == str(GID_COMMUN) and droits[5:6] == "w", message(
        en=f"{DEPOT_HOTE} is `{gid} {droits}`: it must belong to group "
           f"{GID_COMMUN} and give it write access.\n"
           "No single owner suits two writers with different uids; a shared "
           "group does.",
        fr=f"{DEPOT_HOTE} est en `{gid} {droits}` : il doit appartenir au "
           f"groupe {GID_COMMUN} et lui donner l'écriture.\n"
           "Aucun propriétaire unique ne convient à deux écrivains d'uid "
           "différents ; un groupe commun, oui.",
    )
    cree, _ = _cree(host, "visiteur", ".epreuve-visiteur")
    ajoute = _ajoute(host, "visiteur")
    assert not cree and not ajoute, message(
        en="`visiteur`, outside the shared group, writes into the depot "
           f"(new file: {'yes' if cree else 'no'}, line added to the log: "
           f"{'yes' if ajoute else 'no'}).\n"
           "The directory or the log is open to everyone. The shared group is "
           "enough, and it names who may write.",
        fr="`visiteur`, hors du groupe commun, écrit dans le dépôt (nouveau "
           f"fichier : {'oui' if cree else 'non'}, ligne ajoutée au registre : "
           f"{'oui' if ajoute else 'non'}).\n"
           "Le répertoire ou le registre est ouvert à tout le monde. Le "
           "groupe commun suffit, et il nomme qui peut écrire.",
    )
