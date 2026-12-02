"""images-compiler-en-croise-multi-architecture : un index juste, sans émulation.

Les contrôles lisent l'index publié dans le registre du lab, tirent chaque
variante par le digest de son manifeste et lisent l'en-tête ELF du binaire. Le
dernier reconstruit une copie du contexte avec un mot neuf, l'émulation arm64
retirée du noyau : seul un Dockerfile qui compile en croisé passe. Rien ne lit
le texte du Dockerfile ni les commandes tapées.
"""

from __future__ import annotations

import json
import secrets

import pytest

from conftest import lab_host, message

ATELIER = "/opt/lab-croise"
APPLI = f"{ATELIER}/appli"
ETAT = "/root/.lab-croise.json"
REGISTRE = "127.0.0.1:15322"
DEPOT = f"{REGISTRE}/croise"
IMAGE = f"{DEPOT}:1.0"
IMAGE_CONTROLE = f"{DEPOT}:controle"
BUILDER = "dsoxlab-croise-controle"
BUILDKIT = "moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c"
# e_machine de l'en-tête ELF, octets 18 et 19, petit-boutiste.
MACHINES = {"amd64": "3e00", "arm64": "b700"}
NOMS_MACHINE = {"3e00": "x86-64 (amd64)", "b700": "AArch64 (arm64)"}


@pytest.fixture(scope="module")
def host():
    return lab_host("docker.lab")


def _mot_attendu(host) -> str:
    lu = host.run("sudo cat %s", ETAT)
    assert lu.rc == 0, message(
        en="The lab state is missing: run `dsoxlab reset` on this lab.",
        fr="L'état du lab manque : lancez `dsoxlab reset` sur ce lab.",
    )
    return json.loads(lu.stdout)["mot"]


def _variantes(host, reference: str) -> dict[str, str]:
    """Plateforme linux/<arch> vers digest de manifeste, attestations écartées."""
    brut = host.run("docker buildx imagetools inspect --raw %s", reference)
    assert brut.rc == 0, message(
        en=f"{reference} cannot be read from the lab registry: "
           f"{brut.stderr.strip()[-300:]}. Publish it with `--push`.",
        fr=f"{reference} est introuvable dans le registre du lab : "
           f"{brut.stderr.strip()[-300:]}. Publiez-la avec `--push`.",
    )
    index = json.loads(brut.stdout)
    variantes: dict[str, str] = {}
    for entree in index.get("manifests", []):
        plateforme = entree.get("platform", {})
        if plateforme.get("os") == "unknown":
            continue
        cle = f"{plateforme.get('os')}/{plateforme.get('architecture')}"
        if plateforme.get("variant"):
            cle += "/" + plateforme["variant"]
        variantes[cle] = entree["digest"]
    return variantes


def _binaire(host, reference: str, arch: str, digest: str) -> tuple[str, str]:
    """Tire une variante par digest, sort /app et rend (e_machine, mot trouvé ou '')."""
    ref = f"{reference.rsplit(':', 1)[0]}@{digest}"
    dossier = host.run("mktemp -d /tmp/dsoxlab-croise.XXXXXXXX").stdout.strip()
    try:
        tire = host.run("docker pull -q --platform linux/%s %s", arch, ref)
        assert tire.rc == 0, message(
            en=f"Cannot pull the linux/{arch} variant {ref}: {tire.stderr.strip()[-300:]}",
            fr=f"Impossible de tirer la variante linux/{arch} {ref} : {tire.stderr.strip()[-300:]}",
        )
        sorti = host.run(
            "id=$(docker create --platform linux/%s %s) && docker cp -q \"$id:/app\" %s/app; "
            "code=$?; docker rm -f \"$id\" >/dev/null 2>&1; exit $code",
            arch, ref, dossier,
        )
        assert sorti.rc == 0, message(
            en=f"The linux/{arch} variant has no /app executable: {sorti.stderr.strip()[-300:]}",
            fr=f"La variante linux/{arch} n'a pas d'exécutable /app : {sorti.stderr.strip()[-300:]}",
        )
        machine = host.run("od -An -tx1 -j18 -N2 %s/app", dossier).stdout.replace(" ", "").strip()
        mots = host.run("grep -aoE 'mot-[a-z0-9]{12}' %s/app", dossier).stdout.split()
        return machine, (mots[0] if mots else "")
    finally:
        host.run("rm -rf -- %s", dossier)
        host.run("docker image rm -f %s", ref)


def test_l_index_porte_amd64_et_arm64(host):
    variantes = _variantes(host, IMAGE)
    assert sorted(variantes) == ["linux/amd64", "linux/arm64"], message(
        en=f"{IMAGE} must carry exactly linux/amd64 and linux/arm64. It carries: "
           f"{', '.join(sorted(variantes)) or 'no platform (a single-platform manifest)'}.",
        fr=f"{IMAGE} doit porter exactement linux/amd64 et linux/arm64. Elle porte : "
           f"{', '.join(sorted(variantes)) or 'aucune plateforme (un manifeste simple)'}.",
    )
    assert variantes["linux/amd64"] != variantes["linux/arm64"], message(
        en="Both platforms point to the same manifest: they are not two variants.",
        fr="Les deux plateformes désignent le même manifeste : ce ne sont pas deux variantes.",
    )


@pytest.mark.parametrize("arch", ["amd64", "arm64"])
def test_chaque_binaire_est_de_son_architecture(host, arch):
    variantes = _variantes(host, IMAGE)
    digest = variantes.get(f"linux/{arch}")
    assert digest, message(
        en=f"{IMAGE} has no linux/{arch} variant.",
        fr=f"{IMAGE} n'a pas de variante linux/{arch}.",
    )
    machine, mot = _binaire(host, IMAGE, arch, digest)
    assert machine == MACHINES[arch], message(
        en=f"The linux/{arch} variant is labelled {arch}, but its /app is a "
           f"{NOMS_MACHINE.get(machine, machine or 'non-ELF')} binary. The label comes "
           f"from --platform, the instructions come from the compiler: tell Go which "
           f"architecture to produce.",
        fr=f"La variante linux/{arch} est étiquetée {arch}, mais son /app est un binaire "
           f"{NOMS_MACHINE.get(machine, machine or 'non ELF')}. L'étiquette vient de "
           f"--platform, les instructions viennent du compilateur : dites à Go quelle "
           f"architecture produire.",
    )
    attendu = _mot_attendu(host)
    assert mot == attendu, message(
        en=f"The linux/{arch} binary was not built from the current main.go "
           f"(it carries {mot or 'no word'!r}). Rebuild and push again.",
        fr=f"Le binaire linux/{arch} ne vient pas du main.go actuel "
           f"(il porte {mot or 'aucun mot'!r}). Reconstruisez et republiez.",
    )


def test_la_variante_amd64_s_execute(host):
    variantes = _variantes(host, IMAGE)
    digest = variantes.get("linux/amd64")
    assert digest, message(
        en=f"{IMAGE} has no linux/amd64 variant.",
        fr=f"{IMAGE} n'a pas de variante linux/amd64.",
    )
    ref = f"{DEPOT}@{digest}"
    try:
        rendu = host.run("docker run --rm --platform linux/amd64 %s", ref)
    finally:
        host.run("docker image rm -f %s", ref)
    attendu = f"GOARCH=amd64 mot={_mot_attendu(host)}"
    assert rendu.rc == 0 and rendu.stdout.strip() == attendu, message(
        en=f"The linux/amd64 variant must print {attendu!r}. It printed: "
           f"{(rendu.stdout + rendu.stderr).strip()[:200]!r}.",
        fr=f"La variante linux/amd64 doit afficher {attendu!r}. Elle a affiché : "
           f"{(rendu.stdout + rendu.stderr).strip()[:200]!r}.",
    )


@pytest.fixture(scope="module")
def reconstruction(host):
    """Reconstruit une copie du contexte avec un mot neuf, sans cache ni émulation."""
    neuf = "mot-" + secrets.token_hex(6)
    temporaire = host.run("mktemp -d /tmp/dsoxlab-croise-test.XXXXXXXX").stdout.strip()
    assert temporaire.startswith("/tmp/dsoxlab-croise-test."), message(  # noqa: S108 -- VM du lab
        en="Cannot create the isolated trial directory.",
        fr="Impossible de créer le répertoire isolé de l'essai.",
    )
    try:
        retrait = host.run(
            "sudo sh -c 'if test -e /proc/sys/fs/binfmt_misc/qemu-aarch64; then "
            "echo -1 > /proc/sys/fs/binfmt_misc/qemu-aarch64; fi'"
        )
        assert retrait.rc == 0, message(
            en="Cannot remove the arm64 emulation before the trial.",
            fr="Impossible de retirer l'émulation arm64 avant l'essai.",
        )
        copie = host.run("cp -a %s %s/contexte", APPLI, temporaire)
        assert copie.rc == 0, message(
            en="Cannot copy the build context for the trial.",
            fr="Impossible de copier le contexte pour l'essai.",
        )
        mot = host.run(
            "sed -i 's/^const Mot = .*/const Mot = \"%s\"/' %s/contexte/main.go "
            "&& grep -c %s %s/contexte/main.go",
            neuf, temporaire, neuf, temporaire,
        )
        assert mot.rc == 0, message(
            en="main.go no longer has its `const Mot = ...` line: restore it with "
               "`dsoxlab reset`, the mission does not touch the program.",
            fr="main.go n'a plus sa ligne `const Mot = ...` : rétablissez-la par "
               "`dsoxlab reset`, la mission ne touche pas au programme.",
        )
        host.run("docker buildx rm %s", BUILDER)
        cree = host.run(
            "docker buildx create --name %s --driver docker-container "
            "--driver-opt network=host --driver-opt %s",
            BUILDER, f"image={BUILDKIT}",
        )
        assert cree.rc == 0, message(
            en=f"Cannot create the trial builder: {cree.stderr.strip()[-300:]}",
            fr=f"Impossible de créer le builder de l'essai : {cree.stderr.strip()[-300:]}",
        )
        build = host.run(
            "docker buildx build --builder %s --no-cache --progress=plain "
            "--platform linux/amd64,linux/arm64 -t %s --push %s/contexte",
            BUILDER, IMAGE_CONTROLE, temporaire,
        )
        yield build, neuf
    finally:
        host.run("docker buildx rm %s", BUILDER)
        host.run("rm -rf -- %s", temporaire)


def test_reconstruit_en_croise_sans_emulation(host, reconstruction):
    build, neuf = reconstruction
    journal = (build.stdout + build.stderr).strip()
    assert build.rc == 0, message(
        en="A rebuild of your context for linux/amd64 and linux/arm64, with the arm64 "
           "emulation removed, failed: " + journal[-400:] + ". Every RUN of the arm64 "
           "variant needs an emulator: compile once on the build machine, for the "
           "target architecture.",
        fr="Une reconstruction de votre contexte pour linux/amd64 et linux/arm64, "
           "émulation arm64 retirée, a échoué : " + journal[-400:] + ". Chaque RUN de "
           "la variante arm64 exige un émulateur : compilez une seule fois sur la "
           "machine qui construit, pour l'architecture visée.",
    )
    digest = _variantes(host, IMAGE_CONTROLE).get("linux/arm64")
    assert digest, message(
        en="The rebuild published no linux/arm64 variant.",
        fr="La reconstruction n'a publié aucune variante linux/arm64.",
    )
    machine, mot = _binaire(host, IMAGE_CONTROLE, "arm64", digest)
    assert machine == MACHINES["arm64"] and mot == neuf, message(
        en=f"After the program changed, the rebuilt arm64 variant carries a "
           f"{NOMS_MACHINE.get(machine, machine or 'non-ELF')} binary with "
           f"{mot or 'no word'!r} instead of an AArch64 binary with {neuf!r}.",
        fr=f"Après un changement du programme, la variante arm64 reconstruite porte un "
           f"binaire {NOMS_MACHINE.get(machine, machine or 'non ELF')} avec "
           f"{mot or 'aucun mot'!r} au lieu d'un binaire AArch64 avec {neuf!r}.",
    )
