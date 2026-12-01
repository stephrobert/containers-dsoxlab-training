"""Recover a complete delivery without source registry or Docker cache.

Cinq contrôles, un état chacun :

1. l'archive de livraison est là, non vide ;
2. son reçu SHA-256 nomme livraison.tar et correspond à ses octets ;
3. elle porte une configuration d'image et TOUTES les couches publiées, lues
   par un client sans cache sous l'étiquette dsoxlab-air-gap:livree ;
4. rechargée registre d'origine arrêté, l'image garde exactement ses couches ;
5. elle tourne sans réseau ni pull et affiche la release publiée.

L'essai hors ligne (registre arrêté, relecture, rechargement, exécution) se
joue UNE fois, dans une fixture de module qui consigne chaque étape sans rien
asserter sur le travail de l'apprenant : ce sont les tests qui jugent. Une
faute de l'apprenant échoue donc le test concerné, elle ne bloque pas les
autres. Seule une panne du banc lui-même (registre impossible à arrêter ou à
redémarrer) reste une erreur.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import PurePosixPath

import pytest

from conftest import lab_host, message

WORK = "/opt/lab-air-gap"
ARCHIVE = f"{WORK}/livraison.tar"
DELIVERED = "dsoxlab-air-gap:livree"
TRIAL = "dsoxlab-air-gap:verification"
REGISTRY = "dsoxlab-air-gap-registry"
REGISTRY_URL = "http://127.0.0.1:15006/v2/"


@pytest.fixture
def host():
    return lab_host("docker.lab")


def _attendu(host) -> dict:
    """Ce que le setup a relevé à la publication : couches et release."""
    return json.loads(host.file("/root/.lab-air-gap.json").content_string)


def _repertoire_neuf(host) -> str:
    created = host.run("mktemp -d %s", f"{WORK}/verification.XXXXXXXX")
    directory = created.stdout.strip()
    chemin = PurePosixPath(directory)
    if not (created.rc == 0 and chemin.parent == PurePosixPath(WORK)
            and chemin.name.startswith("verification.")):
        pytest.fail(message(
            en="Cannot create a fresh independent archive reader.",
            fr="Impossible de créer un lecteur d'archive indépendant neuf.",
        ))
    return directory


@dataclass
class Lecture:
    """Relecture de l'archive par skopeo, client sans cache."""

    rc: int
    stderr: str = ""
    manifest: dict = field(default_factory=dict)


@dataclass
class EssaiHorsLigne:
    """Chaque étape de l'essai hors ligne, consignée pour les tests."""

    archive_absente: bool = False
    registre_joignable: bool = False
    relecture: Lecture | None = None
    reconditionnement_rc: int | None = None
    chargement_rc: int | None = None
    couches: list[str] = field(default_factory=list)
    execution_rc: int | None = None
    execution_sortie: str = ""


def _lire(host, directory: str) -> Lecture:
    copied = host.run(
        "skopeo copy %s %s", f"docker-archive:{ARCHIVE}:{DELIVERED}", f"dir:{directory}/image",
    )
    if copied.rc != 0:
        return Lecture(copied.rc, copied.stderr)
    manifest = json.loads(host.file(f"{directory}/image/manifest.json").content_string)
    return Lecture(0, manifest=manifest)


def _retirer(host, directory: str) -> None:
    if host.run("rm -rf -- %s", directory).rc != 0:
        pytest.fail(message(
            en="Cannot remove the isolated archive reader.",
            fr="Impossible de retirer le lecteur d'archive isolé.",
        ))


@pytest.fixture(scope="module")
def lecture():
    host = lab_host("docker.lab")
    if not host.file(ARCHIVE).is_file:
        yield None
        return
    directory = _repertoire_neuf(host)
    try:
        yield _lire(host, directory)
    finally:
        _retirer(host, directory)


@pytest.fixture(scope="module")
def essai():
    """Registre arrêté : relire, reconditionner, recharger, exécuter."""
    host = lab_host("docker.lab")
    resultat = EssaiHorsLigne()
    if not host.file(ARCHIVE).is_file:
        resultat.archive_absente = True
        yield resultat
        return
    inspected = host.run("docker inspect %s --format %s", REGISTRY, "{{.State.Running}}")
    if inspected.rc != 0:
        pytest.fail(message(
            en="The source registry bench must still exist.",
            fr="Le registre d'origine du banc doit toujours exister.",
        ))
    running = inspected.stdout.strip() == "true"
    directory = None
    try:
        if running and host.run("docker stop %s", REGISTRY).rc != 0:
            pytest.fail(message(
                en="Cannot stop the source registry for the offline trial.",
                fr="Impossible d'arrêter le registre d'origine pour l'essai hors ligne.",
            ))
        sonde = host.run(f"curl --noproxy '*' --silent --show-error --max-time 3 {REGISTRY_URL}")
        resultat.registre_joignable = sonde.rc != 7
        directory = _repertoire_neuf(host)
        resultat.relecture = _lire(host, directory)
        if resultat.relecture.rc == 0:
            repacked = host.run(
                "skopeo copy %s %s",
                f"dir:{directory}/image", f"docker-archive:{directory}/recovered.tar:{TRIAL}",
            )
            resultat.reconditionnement_rc = repacked.rc
            if repacked.rc == 0:
                loaded = host.run("docker load -i %s", f"{directory}/recovered.tar")
                resultat.chargement_rc = loaded.rc
                if loaded.rc == 0:
                    # SES COUCHES, ET PLUS SON `Id` : voir la note du relevé,
                    # dans setup.yaml. Une image rechargée depuis une archive
                    # ne peut pas porter le digest de l'index publié.
                    identity = host.run(
                        "docker image inspect %s --format %s", TRIAL,
                        "{{range .RootFS.Layers}}{{println .}}{{end}}",
                    )
                    if identity.rc == 0:
                        resultat.couches = identity.stdout.split()
                    product = host.run("docker run --rm --pull never --network none %s", TRIAL)
                    resultat.execution_rc = product.rc
                    resultat.execution_sortie = product.stdout.strip()
        yield resultat
    finally:
        if directory:
            _retirer(host, directory)
        if running:
            if host.run("docker start %s", REGISTRY).rc != 0:
                pytest.fail(message(
                    en="Cannot restore the source registry after the offline trial.",
                    fr="Impossible de restaurer le registre d'origine après l'essai hors ligne.",
                ))
            ready = host.run(
                "curl --noproxy '*' --fail --silent --show-error --retry 10 "
                f"--retry-connrefused --retry-delay 1 --max-time 3 {REGISTRY_URL}"
            )
            if ready.rc != 0:
                pytest.fail(message(
                    en="The restored source registry does not answer.",
                    fr="Le registre d'origine restauré ne répond pas.",
                ))
        if host.run("docker image ls -q --filter reference=%s", TRIAL).stdout.strip():
            host.run("docker image rm -f %s", TRIAL)


def _exiger_l_archive(essai: EssaiHorsLigne) -> None:
    assert not essai.archive_absente, message(
        en="Create the delivery archive before attempting offline recovery.",
        fr="Créez l'archive de livraison avant d'essayer la récupération hors ligne.",
    )


# --------------------------------------------------------------------------
# 1. L'archive de livraison est là
# --------------------------------------------------------------------------

def test_l_archive_de_livraison_est_presente(host):
    archive = host.file(ARCHIVE)
    assert archive.is_file and archive.size > 0, message(
        en=f"Deliver a nonempty Docker archive at {ARCHIVE}, not just a registry reference.",
        fr=f"Livrez une archive Docker non vide dans {ARCHIVE}, pas seulement une référence de registre.",
    )


# --------------------------------------------------------------------------
# 2. Le reçu SHA-256 correspond
# --------------------------------------------------------------------------

def test_le_recu_sha256_correspond_a_l_archive(host):
    checksum = host.file(f"{ARCHIVE}.sha256")
    actual = host.run("sha256sum %s", ARCHIVE)
    assert checksum.is_file and actual.rc == 0, message(
        en="Provide livraison.tar.sha256 and a readable archive.",
        fr="Fournissez livraison.tar.sha256 et une archive lisible.",
    )
    expected_line = actual.stdout.split()[0] + "  livraison.tar"
    assert checksum.content_string.strip() == expected_line, message(
        en="The SHA-256 receipt must name livraison.tar and match its complete current bytes.",
        fr="Le reçu SHA-256 doit nommer livraison.tar et correspondre à tous ses octets actuels.",
    )


# --------------------------------------------------------------------------
# 3. La livraison porte une configuration et toutes les couches
# --------------------------------------------------------------------------

def test_la_livraison_porte_sa_configuration_et_toutes_ses_couches(host, lecture):
    assert lecture is not None, message(
        en=f"Deliver a nonempty Docker archive at {ARCHIVE} first.",
        fr=f"Livrez d'abord une archive Docker non vide dans {ARCHIVE}.",
    )
    assert lecture.rc == 0, message(
        en="A cache-free client cannot read every config and layer from the delivery "
        f"under the tag {DELIVERED}: {lecture.stderr[-600:]}",
        fr="Un client sans cache ne peut pas lire toute la configuration et toutes les "
        f"couches de la livraison sous l'étiquette {DELIVERED} : {lecture.stderr[-600:]}",
    )
    # UNE CONFIGURATION D'IMAGE, ET AUTANT DE COUCHES QUE LA PUBLICATION.
    # Mesuré le 2026-11-02 : le `manifest.json` d'une archive annonce le digest
    # de la CONFIGURATION, quand l'`Id` relevé par le setup est celui de
    # l'index de l'image. Comparer les couches dit la même chose : un export de
    # système de fichiers n'en porterait qu'une, et perdrait sa configuration.
    config = lecture.manifest.get("config", {}).get("digest", "")
    couches = lecture.manifest.get("layers", [])
    assert config.startswith("sha256:") and len(couches) == len(_attendu(host)["couches"]), message(
        en="The delivery must carry an image configuration and every published layer, "
        "not an exported container filesystem.",
        fr="La livraison doit porter une configuration d'image et toutes les couches "
        "publiées, pas un export du système de fichiers d'un conteneur.",
    )


# --------------------------------------------------------------------------
# 4. Rechargée registre arrêté, l'image garde son identité
# --------------------------------------------------------------------------

def test_l_image_rechargee_registre_arrete_garde_ses_couches(host, essai):
    _exiger_l_archive(essai)
    assert not essai.registre_joignable, message(
        en="The source registry must be unreachable during the offline trial.",
        fr="Le registre d'origine doit être inaccessible pendant l'essai hors ligne.",
    )
    assert essai.relecture is not None and essai.relecture.rc == 0, message(
        en="With the source registry stopped, the delivery cannot be read back.",
        fr="Registre d'origine arrêté, la livraison ne se relit pas.",
    )
    assert essai.reconditionnement_rc == 0, message(
        en="Cannot repack the independently recovered delivery for Docker.",
        fr="Impossible de reconditionner la livraison récupérée indépendamment pour Docker.",
    )
    assert essai.chargement_rc == 0, message(
        en="Docker cannot load the recovered offline image.",
        fr="Docker ne peut pas charger l'image récupérée hors ligne.",
    )
    assert essai.couches == _attendu(host)["couches"], message(
        en="The offline image must carry exactly the published layers.",
        fr="L'image hors ligne doit porter exactement les couches publiées.",
    )


# --------------------------------------------------------------------------
# 5. Elle tourne sans réseau ni pull
# --------------------------------------------------------------------------

def test_l_image_rechargee_tourne_sans_reseau_ni_pull(host, essai):
    _exiger_l_archive(essai)
    assert essai.execution_rc is not None, message(
        en="The recovered image could not be loaded, so it could not be run offline.",
        fr="L'image récupérée n'a pas pu être chargée, elle n'a donc pas pu tourner hors ligne.",
    )
    assert essai.execution_rc == 0 and essai.execution_sortie == _attendu(host)["release"], message(
        en="The recovered product must run without pulling or networking and print the "
        "published release.",
        fr="Le produit récupéré doit tourner sans pull ni réseau et afficher la release "
        "publiée.",
    )
