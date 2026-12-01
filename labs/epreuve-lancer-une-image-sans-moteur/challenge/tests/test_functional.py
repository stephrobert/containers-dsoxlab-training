"""test_functional.py : epreuve-lancer-une-image-sans-moteur

Cinq contrôles, un état chacun, lus sur le disque et dans l'état que runc et le
noyau tiennent, jamais dans l'historique :

1. /srv/epreuve/image est un layout OCI qui porte, sous le tag livraison, le
   manifeste linux/amd64 que la référence désignait au run, et digest.txt le
   consigne ;
2. blobs.sha256 couvre chaque blob du layout et chaque somme est juste ;
3. /srv/epreuve/bundle a un config.json valide et un rootfs tiré de busybox ;
4. le conteneur escale tourne depuis ce bundle, et se nomme quai-nord ;
5. son cgroup plafonne la mémoire à 64 Mio.

Aucun n'est vrai avant le travail : au départ, /srv/epreuve est vide.
"""

from __future__ import annotations

import json
import shlex

import pytest

from conftest import lab_host, lab_target_host, message

RACINE = "/srv/epreuve"
IMAGE = f"{RACINE}/image"
BUNDLE = f"{RACINE}/bundle"
TAG = "livraison"
ID = "escale"
NOM = "quai-nord"
PLAFOND = 64 * 1024 * 1024


@pytest.fixture(scope="module")
def host():
    return lab_host(lab_target_host("oci.lab"))


def _json_root(host, chemin: str) -> dict | None:
    res = host.run(f"sudo cat {shlex.quote(chemin)} 2>/dev/null")
    if res.rc != 0 or not res.stdout.strip():
        return None
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError:
        return None


def _etat(host) -> dict:
    res = host.run(f"sudo runc state {ID} 2>/dev/null")
    return json.loads(res.stdout) if res.rc == 0 and res.stdout.strip() else {}


# --------------------------------------------------------------------------
# 1. L'image est copiée au digest de la référence
# --------------------------------------------------------------------------

def test_l_image_est_copiee_au_digest_de_la_reference(host):
    attendu = (_json_root(host, "/root/.epreuve-sans-moteur.json") or {}).get("manifeste")
    assert attendu, message(
        en="The reference digest recorded at run time is missing: run "
        "`dsoxlab run epreuve-lancer-une-image-sans-moteur` again.",
        fr="Le digest de la référence relevé au run est absent : relancez "
        "`dsoxlab run epreuve-lancer-une-image-sans-moteur`.",
    )
    index = _json_root(host, f"{IMAGE}/index.json")
    assert index is not None, message(
        en=f"{IMAGE} is not an OCI layout: no readable index.json.",
        fr=f"{IMAGE} n'est pas un layout OCI : aucun index.json lisible.",
    )
    sous_le_tag = [
        m.get("digest") for m in index.get("manifests", [])
        if (m.get("annotations") or {}).get("org.opencontainers.image.ref.name") == TAG
    ]
    assert sous_le_tag == [attendu], message(
        en=f"Under the tag {TAG}, the layout holds {sous_le_tag or 'nothing'}. Expected "
        "the digest of the linux/amd64 manifest the reference points to.",
        fr=f"Sous le tag {TAG}, le layout porte {sous_le_tag or 'rien'}. Attendu : le "
        "digest du manifeste linux/amd64 que la référence désigne.",
    )
    note = host.run(f"sudo cat {RACINE}/digest.txt 2>/dev/null").stdout.strip()
    assert note == attendu, message(
        en=f"digest.txt reads \"{note}\": it must record, on one line, the digest the "
        f"layout holds under the tag {TAG}, the linux/amd64 manifest, not the index.",
        fr=f"digest.txt contient « {note} » : il doit consigner, sur une ligne, le "
        f"digest que le layout porte sous le tag {TAG}, celui du manifeste "
        "linux/amd64, pas celui de l'index.",
    )


# --------------------------------------------------------------------------
# 2. Chaque blob de la copie est vérifié
# --------------------------------------------------------------------------

def test_chaque_blob_de_la_copie_est_verifie(host):
    blobs = host.run(f"sudo sh -c 'cd {IMAGE} 2>/dev/null && find blobs -type f | sort'")
    presents = set(blobs.stdout.split()) if blobs.rc == 0 else set()
    assert presents, message(
        en=f"No blob under {IMAGE}/blobs: copy the image first.",
        fr=f"Aucun blob sous {IMAGE}/blobs : copiez d'abord l'image.",
    )
    recu = host.run(f"sudo cat {RACINE}/blobs.sha256 2>/dev/null")
    listes = {
        ligne.split(maxsplit=1)[1].lstrip("*").removeprefix("./")
        for ligne in recu.stdout.splitlines() if len(ligne.split(maxsplit=1)) == 2
    }
    oublies = sorted(presents - listes)
    assert recu.rc == 0 and not oublies, message(
        en=f"blobs.sha256 does not cover every blob of the copy. Missing: "
        f"{oublies or 'the receipt itself'}. Paths are relative to {IMAGE}.",
        fr=f"blobs.sha256 ne couvre pas chaque blob de la copie. Manquent : "
        f"{oublies or 'le reçu lui-même'}. Les chemins sont relatifs à {IMAGE}.",
    )
    controle = host.run(f"sudo sh -c 'cd {IMAGE} && sha256sum --quiet -c ../blobs.sha256' 2>&1")
    assert controle.rc == 0, message(
        en=f"sha256sum -c fails from {IMAGE}: {controle.stdout.strip()[-400:]}",
        fr=f"sha256sum -c échoue depuis {IMAGE} : {controle.stdout.strip()[-400:]}",
    )


# --------------------------------------------------------------------------
# 3. Le bundle est fabriqué depuis cette image
# --------------------------------------------------------------------------

def test_le_bundle_est_fabrique_depuis_cette_image(host):
    config = _json_root(host, f"{BUNDLE}/config.json")
    assert config is not None and config.get("ociVersion"), message(
        en=f"No valid config.json in {BUNDLE}. A bundle is a rootfs and a config.json "
        "next to it.",
        fr=f"Aucun config.json valide dans {BUNDLE}. Un bundle, c'est un rootfs et un "
        "config.json à côté.",
    )
    busybox = host.run(f"sudo test -x {BUNDLE}/rootfs/bin/busybox")
    assert busybox.rc == 0, message(
        en=f"{BUNDLE}/rootfs does not hold busybox: the root filesystem comes from the "
        "copied image.",
        fr=f"{BUNDLE}/rootfs ne porte pas busybox : le système de fichiers racine vient "
        "de l'image copiée.",
    )


# --------------------------------------------------------------------------
# 4. Le conteneur tourne sous le nom imposé
# --------------------------------------------------------------------------

def test_le_conteneur_tourne_sous_le_nom_impose(host):
    etat = _etat(host)
    assert etat.get("status") == "running" and etat.get("bundle") == BUNDLE, message(
        en=f"runc sees {ID} as \"{etat.get('status', 'absent')}\", from "
        f"\"{etat.get('bundle', 'no bundle')}\". Expected: running, from {BUNDLE}.",
        fr=f"runc voit {ID} « {etat.get('status', 'absent')} », depuis "
        f"« {etat.get('bundle', 'aucun bundle')} ». Attendu : running, depuis {BUNDLE}.",
    )
    nom = host.run(f"sudo runc exec {ID} hostname 2>&1")
    assert nom.rc == 0 and nom.stdout.strip() == NOM, message(
        en=f"Inside the container, hostname answers \"{nom.stdout.strip()}\". Expected {NOM}.",
        fr=f"Dans le conteneur, hostname répond « {nom.stdout.strip()} ». Attendu : {NOM}.",
    )


# --------------------------------------------------------------------------
# 5. Le plafond mémoire est appliqué dans son cgroup
# --------------------------------------------------------------------------

def test_le_plafond_memoire_est_applique_dans_son_cgroup(host):
    pid = _etat(host).get("pid")
    assert pid, message(
        en=f"No running {ID} container: its cgroup cannot be read.",
        fr=f"Aucun conteneur {ID} en marche : son cgroup ne peut pas être lu.",
    )
    ligne = host.run(f"sudo cat /proc/{int(pid)}/cgroup").stdout.strip()
    chemin = ligne.split("::", 1)[1] if ligne.startswith("0::") else ""
    valeur = host.run(f"sudo cat /sys/fs/cgroup{shlex.quote(chemin)}/memory.max 2>&1").stdout.strip()
    assert chemin and valeur == str(PLAFOND), message(
        en=f"The cgroup of {ID} ({chemin or 'unknown'}) has memory.max = \"{valeur}\". "
        f"Expected {PLAFOND} bytes (64 MiB).",
        fr=f"Le cgroup de {ID} ({chemin or 'inconnu'}) porte memory.max = « {valeur} ». "
        f"Attendu : {PLAFOND} octets (64 Mio).",
    )
