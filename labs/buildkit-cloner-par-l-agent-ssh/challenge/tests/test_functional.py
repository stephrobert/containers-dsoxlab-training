"""buildkit-cloner-par-l-agent-ssh : cloner un dépôt privé par l'agent SSH.

Les contrôles lisent l'image de l'apprenant, puis reconstruisent une copie de
son contexte : une fois avec l'agent et un dépôt dont le contenu vient de
changer, une fois sans `--ssh`. Ils jugent l'image et le comportement du build,
jamais le texte du Dockerfile ni les commandes tapées.
"""

from __future__ import annotations

import json
import secrets
from pathlib import PurePosixPath

import pytest

from conftest import fuites_dans_l_image, lab_host, lab_host_ip, message

ATELIER = "/opt/lab-buildkit-agent"
APPLI = f"{ATELIER}/appli"
CLE = f"{ATELIER}/cle-depot"
ETAT = "/root/.lab-buildkit-agent.json"
IMAGE = "dsoxlab-agent:finale"
IMAGE_ESSAI = "dsoxlab-agent:test"
SERVEUR = "dsoxlab-agent-depot"


@pytest.fixture(scope="module")
def host():
    return lab_host("docker.lab")


def _module_attendu(host) -> str:
    lu = host.run("sudo cat %s", ETAT)
    assert lu.rc == 0, message(
        en="The lab state is missing: run `dsoxlab reset` on this lab.",
        fr="L'état du lab manque : lancez `dsoxlab reset` sur ce lab.",
    )
    return json.loads(lu.stdout)["module"]


def _corps_de_la_cle(host) -> list[str]:
    """Deux lignes du milieu de la clé privée : uniques, et absentes de tout binaire."""
    lu = host.run("sudo cat %s", CLE)
    assert lu.rc == 0, message(
        en=f"{CLE} is missing: run `dsoxlab reset` on this lab.",
        fr=f"{CLE} manque : lancez `dsoxlab reset` sur ce lab.",
    )
    lignes = [ligne for ligne in lu.stdout.splitlines() if ligne and not ligne.startswith("-----")]
    return lignes[1:3]


def _exiger_l_image(host) -> None:
    present = host.run("docker image inspect %s", IMAGE)
    assert present.rc == 0, message(
        en=f"Build {IMAGE} from {APPLI} first.",
        fr=f"Construisez d'abord {IMAGE} depuis {APPLI}.",
    )


def test_l_image_rend_le_module_du_depot(host):
    _exiger_l_image(host)
    rendu = host.run("docker run --rm %s", IMAGE)
    attendu = _module_attendu(host)
    assert rendu.rc == 0 and rendu.stdout.strip() == attendu, message(
        en=f"`docker run --rm {IMAGE}` must print the content of module.txt cloned "
           f"from the private repository. It printed: {rendu.stdout.strip()[:120]!r}.",
        fr=f"`docker run --rm {IMAGE}` doit afficher le contenu de module.txt cloné "
           f"depuis le dépôt privé. Il a affiché : {rendu.stdout.strip()[:120]!r}.",
    )


def test_aucune_cle_privee_dans_l_image(host):
    _exiger_l_image(host)
    surfaces = fuites_dans_l_image(host, IMAGE, *_corps_de_la_cle(host))
    assert not surfaces, message(
        en="The private key is still in the image: " + ", ".join(surfaces[:5])
           + ". Deleting it in the same RUN, or in a later one, does not remove the "
           "COPY layer. Let the SSH agent sign for the clone instead.",
        fr="La clé privée est toujours dans l'image : " + ", ".join(surfaces[:5])
           + ". La supprimer dans le même RUN, ou dans un RUN suivant, ne retire "
           "pas la couche du COPY. Faites signer le clone par l'agent SSH.",
    )
    env = host.run("docker image inspect -f '{{json .Config.Env}}' %s", IMAGE)
    assert "SSH_AUTH_SOCK" not in env.stdout, message(
        en="SSH_AUTH_SOCK is set in the image environment: the agent socket only "
           "exists during the RUN that mounts it.",
        fr="SSH_AUTH_SOCK est défini dans l'environnement de l'image : la socket de "
           "l'agent n'existe que pendant le RUN qui la monte.",
    )


def test_la_cle_n_est_plus_dans_le_contexte(host):
    _exiger_l_image(host)
    corps = _corps_de_la_cle(host)
    trouve = host.run(
        "sudo grep -rlF -e %s -e 'PRIVATE KEY' %s", corps[0], APPLI,
    )
    fichiers = [PurePosixPath(f).name for f in trouve.stdout.split()]
    assert trouve.rc == 1, message(
        en=f"A private key is still in the build context {APPLI}: {', '.join(fichiers)}. "
           f"The key stays in {CLE}, loaded into the agent with ssh-add.",
        fr=f"Une clé privée est encore dans le contexte de build {APPLI} : "
           f"{', '.join(fichiers)}. La clé reste dans {CLE}, chargée dans l'agent "
           f"par ssh-add.",
    )


@pytest.fixture(scope="module")
def essais(host):
    """Reconstruit une copie du contexte : avec l'agent sur un dépôt changé, puis sans --ssh."""
    _exiger_l_image(host)
    original = _module_attendu(host)
    neuf = "module-" + secrets.token_hex(10)
    temporaire = host.run("mktemp -d /tmp/dsoxlab-agent-test.XXXXXXXX").stdout.strip()
    assert temporaire.startswith("/tmp/dsoxlab-agent-test."), message(  # noqa: S108 -- VM du lab
        en="Cannot create the isolated trial directory.",
        fr="Impossible de créer le répertoire isolé des essais.",
    )
    pousser = (
        "docker exec -u git %s sh -c "
        "'set -e; rm -rf /tmp/p; git clone -q /srv/git/outils.git /tmp/p; cd /tmp/p; "
        "git config user.email depot@lab.invalid; git config user.name depot; "
        "printf \"%%s\\n\" \"$1\" > module.txt; git commit -qam essai; "
        "git push -q origin HEAD:master; rm -rf /tmp/p' _ %s"
    )
    try:
        copie = host.run("cp -a %s %s/contexte", APPLI, temporaire)
        assert copie.rc == 0, message(
            en="Cannot copy the build context for the trials.",
            fr="Impossible de copier le contexte pour les essais.",
        )
        change = host.run(pousser, SERVEUR, neuf)
        assert change.rc == 0, message(
            en=f"Cannot change the private repository for the trial: {change.stderr[-300:]}",
            fr=f"Impossible de changer le dépôt privé pour l'essai : {change.stderr[-300:]}",
        )
        hote = f"DEPOT_HOTE={lab_host_ip('docker.lab')}"
        avec = host.run(
            "eval \"$(ssh-agent -s)\" >/dev/null && ssh-add -q %s "
            "&& docker build --no-cache --progress=plain --ssh default "
            "--build-arg %s -t %s %s/contexte; code=$?; ssh-agent -k >/dev/null; exit $code",
            CLE, hote, IMAGE_ESSAI, f"{temporaire}",
        )
        rendu = host.run("docker run --rm %s", IMAGE_ESSAI) if avec.rc == 0 else None
        sans = host.run(
            "SSH_AUTH_SOCK= docker build --no-cache --progress=plain "
            "--build-arg %s -t %s-sans %s/contexte",
            hote, IMAGE_ESSAI, temporaire,
        )
        yield avec, rendu, neuf, sans
    finally:
        host.run(pousser, SERVEUR, original)
        host.run("rm -rf -- %s", temporaire)
        host.run("docker image rm -f %s %s-sans", IMAGE_ESSAI, IMAGE_ESSAI)


def test_reconstruit_sur_un_depot_neuf_avec_l_agent(essais):
    avec, rendu, neuf, _ = essais
    assert avec.rc == 0, message(
        en="A rebuild of your context with `--ssh default` and the key loaded in "
           "an agent failed: " + (avec.stdout + avec.stderr).strip()[-400:],
        fr="Une reconstruction de votre contexte avec `--ssh default` et la clé "
           "chargée dans un agent a échoué : " + (avec.stdout + avec.stderr).strip()[-400:],
    )
    assert rendu is not None and rendu.stdout.strip() == neuf, message(
        en="After the repository changed, the rebuilt image does not print the new "
           "module: the Dockerfile must clone the repository at build time.",
        fr="Après un changement du dépôt, l'image reconstruite n'affiche pas le "
           "nouveau module : le Dockerfile doit cloner le dépôt pendant le build.",
    )


def test_le_build_refuse_de_partir_sans_agent(essais):
    _, _, _, sans = essais
    sortie = (sans.stdout + sans.stderr).strip()
    assert sans.rc != 0, message(
        en="A rebuild without `--ssh` and without cache succeeded: the image does "
           "not depend on the agent, so a key still reaches the build another way.",
        fr="Une reconstruction sans `--ssh` et sans cache a réussi : l'image ne "
           "dépend pas de l'agent, une clé atteint donc encore le build autrement.",
    )
    assert "unset ssh forward key" in sortie, message(
        en="Without `--ssh`, the build failed, but late: " + sortie[-200:]
           + ". Declare the mount with required=true so BuildKit refuses to run "
           "the step and names the missing agent.",
        fr="Sans `--ssh`, le build a échoué, mais tard : " + sortie[-200:]
           + ". Déclarez le montage avec required=true pour que BuildKit refuse "
           "de lancer l'étape et nomme l'agent manquant.",
    )
