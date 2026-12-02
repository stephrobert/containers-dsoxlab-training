"""Tests fonctionnels du lab reseau-interne : cinq contrôles de poids égal.

CE QUE CE LAB PROUVE. Qu'on sait poser trois postures réseau sur des
conteneurs qui TOURNENT, sans les recréer :

  - `trieur` : plus aucun réseau, comme `--network none`, mais obtenu à chaud ;
  - `stock` et `calcul` : confinés sur un réseau `--internal`, ils se parlent
    par leur nom et ne sortent pas ;
  - `guichet` : relié au réseau interne ET au réseau par défaut, il joint
    `stock` et sort encore. La leçon montre ce double rattachement comme un
    piège ; ici, il est voulu.

La leçon recrée ses conteneurs avec la bonne option. Ce lab interdit de
recréer : les identifiants sont relevés au setup, et chaque contrôle les
compare. Les gestes à transposer sont `docker network connect` et
`docker network disconnect`.

MESURÉ AVANT D'ÊTRE ÉCRIT, sur docker.lab (Docker 29.9.2) le 2026-12-02 :
`docker network disconnect bridge` ne laisse que `lo` ; un conteneur relié à
`bridge` et à un réseau interne joint le témoin et les membres par leur nom.

COMMENT « SORTIR » EST MESURÉ, et c'est une décision. Contre un témoin publié
sur l'adresse routable de la machine, jamais contre Internet. Un lab qui
dépendrait d'un accès sortant échouerait sur une machine isolée, et son message
parlerait d'isolation réussie alors qu'il n'y a pas de réseau du tout.

LE TÉMOIN EST PROTÉGÉ. « Ne joint pas le témoin » serait vrai si `dehors`
disparaissait. Un préalable vérifie donc qu'il tourne et qu'il répond depuis
l'hôte.

AUCUNE ADRESSE N'EST ÉCRITE DANS CE FICHIER. L'adresse routable est déduite de
la route par défaut au moment de la notation.

UNE PRÉCISION SUR L'ÉLÉVATION. `lab_host()` ouvre la machine avec `sudo=true` :
le relevé des identifiants, en 0600, n'est lisible que par root.
"""

from __future__ import annotations

import pytest

from conftest import lab_host, message

TEMOIN = "dehors"
TRIEUR = "trieur"
STOCK = "stock"
CALCUL = "calcul"
GUICHET = "guichet"
PORT_TEMOIN = 18090
RESEAU_DEMANDE = "quarantaine"
SOUS_RESEAU_DEMANDE = "172.29.19.0/24"
RELEVE = "/var/lib/dsoxlab/reseau-interne/identifiants"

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
def routable(host) -> str:
    """L'adresse routable de la machine, déduite de sa route par défaut.

    Jamais écrite en dur : une adresse figée dans un test est une panne
    différée, qui se déclenche au premier changement de plan d'adressage.
    """
    res = host.run(
        "ip -o -4 route get 1.1.1.1 "
        "| awk '{for (i = 1; i <= NF; i++) if ($i == \"src\") print $(i + 1)}'"
    )
    adresse = res.stdout.strip()
    if not adresse:
        pytest.skip(message(
            en="the machine has no routable address: outbound reachability "
               "cannot be measured",
            fr="la machine n'a aucune adresse routable : la sortie ne peut pas "
               "être mesurée",
        ))
    return adresse


@pytest.fixture(scope="module")
def temoin_repond(host, routable) -> str:
    """Le témoin tourne et répond, sinon les contrôles ne prouvent rien.

    Sans lui, « ne joint pas le témoin » serait vrai parce qu'il n'y a plus de
    témoin. Un contrôle qu'on satisfait en retirant le sujet ne mesure rien.
    """
    etat = host.run(
        "docker container inspect %s --format %s", TEMOIN, "{{.State.Status}}"
    )
    if etat.rc != 0 or etat.stdout.strip() != "running":
        pytest.fail(message(
            en=f"the witness `{TEMOIN}` is not running. It must not be "
               "touched: it holds the role of everything outside the container "
               "network, and without it the isolation checks prove nothing. "
               "Replay the lab with `dsoxlab reset`.",
            fr=f"le témoin `{TEMOIN}` ne tourne pas. Il ne doit pas être "
               "touché : il tient le rôle de tout ce qui est hors du réseau des "
               "conteneurs, et sans lui les contrôles d'isolation ne prouvent "
               "rien. Rejouez le lab avec `dsoxlab reset`.",
        ))
    for _ in range(4):
        res = host.run("nc -w 3 %s %s", routable, str(PORT_TEMOIN))
        if "jeton=" in res.stdout:
            return routable
    pytest.fail(message(
        en=f"the witness `{TEMOIN}` does not answer on "
           f"{routable}:{PORT_TEMOIN}. Its publication has been changed, and "
           "the isolation checks would pass for the wrong reason.",
        fr=f"le témoin `{TEMOIN}` ne répond pas sur "
           f"{routable}:{PORT_TEMOIN}. Sa publication a été modifiée, et les "
           "contrôles d'isolation passeraient pour une mauvaise raison.",
    ))
    return routable


@pytest.fixture(scope="module")
def releve(host) -> dict[str, str]:
    """Les identifiants relevés par le setup, avant tout travail.

    Sans ce relevé, rien ne distinguerait un conteneur isolé à chaud d'un
    conteneur détruit puis relancé avec `--network none`, qui est la démarche
    de la leçon et que ce lab écarte.
    """
    res = host.run("cat %s", RELEVE)
    if res.rc != 0:
        pytest.fail(message(
            en="the identifier record written by the setup is missing. "
               "Replay the lab with `dsoxlab reset`.",
            fr="le relevé des identifiants posé par le setup est absent. "
               "Rejouez le lab avec `dsoxlab reset`.",
        ))
    lignes = (ligne.split() for ligne in res.stdout.splitlines())
    return {morceaux[0]: morceaux[1] for morceaux in lignes if len(morceaux) == 2}


def _le_meme_tourne(host, releve: dict[str, str], nom: str) -> None:
    """Le préalable de chaque contrôle : le conteneur du setup, en marche.

    Un identifiant différent veut dire que le conteneur a été recréé. C'est
    la démarche de la leçon, et précisément celle que ce lab interdit.
    """
    res = host.run(
        "docker container inspect %s --format %s", nom, "{{.Id}} {{.State.Status}}"
    )
    if res.rc != 0:
        pytest.fail(message(
            en=f"container `{nom}` does not exist. It must not be removed: "
               "this lab isolates the containers that are running, without "
               "recreating them. Replay the lab with `dsoxlab reset`.",
            fr=f"le conteneur `{nom}` n'existe pas. Il ne doit pas être "
               "supprimé : ce lab isole les conteneurs qui tournent, sans les "
               "recréer. Rejouez le lab avec `dsoxlab reset`.",
        ))
    ident, etat = (res.stdout.split() + ["", ""])[:2]
    if ident != releve.get(nom):
        pytest.fail(message(
            en=f"container `{nom}` is not the one the setup started: it has "
               "been recreated. Here a container's network is changed while it "
               "runs, with `docker network connect` and `docker network "
               "disconnect`. Replay the lab with `dsoxlab reset`.",
            fr=f"le conteneur `{nom}` n'est pas celui que le setup a lancé : "
               "il a été recréé. Ici, le réseau d'un conteneur se change "
               "pendant qu'il tourne, avec `docker network connect` et "
               "`docker network disconnect`. Rejouez le lab avec "
               "`dsoxlab reset`.",
        ))
    if etat != "running":
        pytest.fail(message(
            en=f"container `{nom}` is in state `{etat}`, not `running`. A "
               "stopped container is not isolated, it is absent.",
            fr=f"le conteneur `{nom}` est dans l'état `{etat}`, pas `running`. "
               "Un conteneur arrêté n'est pas isolé, il est absent.",
        ))


def _reseaux(host, nom: str) -> set[str]:
    """Les réseaux auxquels un conteneur est rattaché, lus dans le moteur."""
    res = host.run(
        "docker container inspect %s --format %s",
        nom,
        "{{range $r, $v := .NetworkSettings.Networks}}{{println $r}}{{end}}",
    )
    return {ligne.strip() for ligne in res.stdout.splitlines() if ligne.strip()}


def _joint(host, depuis: str, adresse: str, port: int) -> bool:
    """Vrai si un conteneur REÇOIT la réponse du service visé.

    La réponse est lue, jamais la seule connexion : le proxy de Docker accepte
    avant que quoi que ce soit écoute, donc un `connect()` réussi ne prouve
    rien.
    """
    for _ in range(3):
        res = host.run("docker exec %s nc -w 3 %s %s", depuis, adresse, str(port))
        if "jeton=" in res.stdout:
            return True
    return False


def _noms_d_interface(lignes: list[str]) -> str:
    """Les noms d'interface d'une sortie `ip -o link`, pour un message lisible."""
    noms = []
    for ligne in lignes:
        morceaux = ligne.split(":")
        if len(morceaux) > 1:
            noms.append(morceaux[1].strip().split("@")[0])
    return ", ".join(noms) if noms else "?"


def test_le_trieur_n_a_plus_aucune_interface(host, releve) -> None:
    """Plus aucun réseau, obtenu sur le conteneur qui tourne.

    Le contrôle regarde les interfaces DANS le conteneur, pas ce que le moteur
    déclare : après un `disconnect`, `HostConfig.NetworkMode` garde sa valeur
    de création, alors que l'effet est là.
    """
    _le_meme_tourne(host, releve, TRIEUR)
    res = host.run("docker exec %s ip -o link", TRIEUR)
    assert res.rc == 0, message(
        en=f"cannot list `{TRIEUR}`'s interfaces: {res.stderr.strip()}",
        fr=f"impossible de lister les interfaces de `{TRIEUR}` : "
           f"{res.stderr.strip()}",
    )
    hors_loopback = [
        ligne.strip()
        for ligne in res.stdout.splitlines()
        if ligne.strip() and ": lo:" not in ligne
    ]
    assert not hors_loopback, message(
        en=f"`{TRIEUR}` still has {len(hors_loopback)} network interface(s) "
           "besides the loopback:\n"
           f"  {_noms_d_interface(hors_loopback)}\n"
           "Each interface comes from a network the container is attached to. "
           "Detach it from every network, without recreating it.",
        fr=f"`{TRIEUR}` porte encore {len(hors_loopback)} interface(s) réseau "
           "en plus du loopback :\n"
           f"  {_noms_d_interface(hors_loopback)}\n"
           "Chaque interface vient d'un réseau auquel le conteneur est "
           "rattaché. Détachez-le de tous ses réseaux, sans le recréer.",
    )


def test_le_trieur_ne_joint_rien(host, releve, temoin_repond) -> None:
    """La conséquence observable, mesurée et pas déduite.

    Le contrôle précédent lit la configuration ; celui-ci éprouve ce que le
    conteneur peut faire. Les deux peuvent diverger.
    """
    _le_meme_tourne(host, releve, TRIEUR)
    assert not _joint(host, TRIEUR, temoin_repond, PORT_TEMOIN), message(
        en=f"`{TRIEUR}` still reaches the witness `{TEMOIN}` at "
           f"{temoin_repond}:{PORT_TEMOIN}.\n"
           "A container with no network reaches nothing at all.",
        fr=f"`{TRIEUR}` joint encore le témoin `{TEMOIN}` en "
           f"{temoin_repond}:{PORT_TEMOIN}.\n"
           "Un conteneur sans réseau ne joint plus rien du tout.",
    )


def test_la_quarantaine_existe_et_est_interne(host) -> None:
    """Un réseau dont on a déclaré qu'il ne sort pas, avec un plan imposé."""
    res = host.run("docker network inspect %s --format %s",
                   RESEAU_DEMANDE, "{{.Internal}}")
    assert res.rc == 0, message(
        en=f"no network named `{RESEAU_DEMANDE}` exists: {res.stderr.strip()}\n"
           "It has to be created, declared internal, with the subnet "
           f"{SOUS_RESEAU_DEMANDE}.",
        fr=f"aucun réseau nommé `{RESEAU_DEMANDE}` n'existe : "
           f"{res.stderr.strip()}\n"
           "Il faut le créer, déclaré interne, avec le sous-réseau "
           f"{SOUS_RESEAU_DEMANDE}.",
    )
    assert res.stdout.strip() == "true", message(
        en=f"`{RESEAU_DEMANDE}` exists but is not internal.\n"
           "An ordinary network lets its members out. An internal one gives "
           "them no default route at all, which is what confines them.",
        fr=f"`{RESEAU_DEMANDE}` existe mais n'est pas interne.\n"
           "Un réseau ordinaire laisse sortir ses membres. Un réseau interne ne "
           "leur donne aucune route par défaut, et c'est ce qui les confine.",
    )
    sous = host.run("docker network inspect %s --format %s",
                    RESEAU_DEMANDE, "{{(index .IPAM.Config 0).Subnet}}")
    assert sous.stdout.strip() == SOUS_RESEAU_DEMANDE, message(
        en=f"`{RESEAU_DEMANDE}` carries the subnet {sous.stdout.strip()}, not "
           f"{SOUS_RESEAU_DEMANDE}.",
        fr=f"`{RESEAU_DEMANDE}` porte le sous-réseau {sous.stdout.strip()}, pas "
           f"{SOUS_RESEAU_DEMANDE}.",
    )


def test_stock_et_calcul_se_parlent_sans_sortir(host, releve, temoin_repond) -> None:
    """L'isolation utile : les deux se parlent, et ni l'un ni l'autre ne sort.

    Rattacher un conteneur au réseau interne ne le retire pas du réseau par
    défaut : tant qu'il y reste, il sort.
    """
    for nom in (STOCK, CALCUL):
        _le_meme_tourne(host, releve, nom)
        reseaux = _reseaux(host, nom)
        assert RESEAU_DEMANDE in reseaux, message(
            en=f"`{nom}` is not attached to `{RESEAU_DEMANDE}`.\n"
               f"  it is on: {', '.join(sorted(reseaux)) or '(nothing)'}",
            fr=f"`{nom}` n'est pas rattaché à `{RESEAU_DEMANDE}`.\n"
               f"  il est sur : {', '.join(sorted(reseaux)) or '(rien)'}",
        )

    assert _joint(host, CALCUL, STOCK, 80), message(
        en=f"`{CALCUL}` does not reach `{STOCK}` by its name on port 80.\n"
           "Members of the same user-defined network resolve each other's "
           "names. Check that both are attached to it.",
        fr=f"`{CALCUL}` ne joint pas `{STOCK}` par son nom sur le port 80.\n"
           "Les membres d'un même réseau défini par l'utilisateur résolvent "
           "leurs noms. Vérifiez que les deux y sont rattachés.",
    )

    for nom in (STOCK, CALCUL):
        assert not _joint(host, nom, temoin_repond, PORT_TEMOIN), message(
            en=f"`{nom}` still reaches the witness `{TEMOIN}` at "
               f"{temoin_repond}:{PORT_TEMOIN}, so it is not confined.\n"
               "Joining the internal network does not remove it from the "
               "default one, and the default one lets it out.",
            fr=f"`{nom}` joint encore le témoin `{TEMOIN}` en "
               f"{temoin_repond}:{PORT_TEMOIN} : il n'est donc pas confiné.\n"
               "Rejoindre le réseau interne ne le retire pas du réseau par "
               "défaut, et c'est par celui-là qu'il sort.",
        )


def test_le_guichet_joint_le_stock_et_sort_encore(host, releve, temoin_repond) -> None:
    """Le double rattachement, voulu cette fois.

    `guichet` doit parler à `stock`, donc être sur le réseau interne. Il doit
    aussi sortir, donc garder le réseau par défaut. Le retirer de `bridge` le
    confinerait à tort ; ne pas le rattacher à la quarantaine le laisserait
    sans accès au stock.
    """
    _le_meme_tourne(host, releve, GUICHET)
    assert _joint(host, GUICHET, STOCK, 80), message(
        en=f"`{GUICHET}` does not reach `{STOCK}` by its name on port 80.\n"
           f"A name only resolves between members of the same user-defined "
           f"network: `{GUICHET}` has to join `{RESEAU_DEMANDE}`.",
        fr=f"`{GUICHET}` ne joint pas `{STOCK}` par son nom sur le port 80.\n"
           "Un nom ne se résout qu'entre membres d'un même réseau défini par "
           f"l'utilisateur : `{GUICHET}` doit rejoindre `{RESEAU_DEMANDE}`.",
    )
    assert _joint(host, GUICHET, temoin_repond, PORT_TEMOIN), message(
        en=f"`{GUICHET}` no longer reaches the witness `{TEMOIN}` at "
           f"{temoin_repond}:{PORT_TEMOIN}.\n"
           "It must keep going out: it has to stay on the default network as "
           f"well as on `{RESEAU_DEMANDE}`.",
        fr=f"`{GUICHET}` ne joint plus le témoin `{TEMOIN}` en "
           f"{temoin_repond}:{PORT_TEMOIN}.\n"
           "Il doit continuer à sortir : il reste sur le réseau par défaut en "
           f"plus de `{RESEAU_DEMANDE}`.",
    )
