"""Tests fonctionnels du lab images-optimiser-la-taille : quatre contrôles de poids égal.

CE QUE CE LAB PROUVE. Qu'une image peut porter deux fois le même fichier sans
que rien ne le montre dans le conteneur. Deux causes sont posées par le setup,
et aucune n'est celle que la leçon corrige (un nettoyage joué une instruction
trop tard) :

- un `RUN sed -i` modifie le catalogue APRÈS sa copie : la couche du `RUN`
  enregistre le fichier entier une seconde fois, pour une ligne changée ;
- `COPY .` emporte `catalogue.txt.orig`, la copie qu'une édition a laissée
  dans le contexte.

Le conteneur, lui, est juste : un seul catalogue visible, au bon site. Le
défaut ne se voit qu'à la pesée des couches.

UN CONTRÔLE PAR CAUSE. Le deuxième refuse la copie de sauvegarde, le troisième
refuse le fichier porté deux fois. Une correction qui ne traite qu'une cause
rend donc 3/4, et le message dit laquelle reste.

AUCUN SEUIL N'EST ÉCRIT DANS CE FICHIER. Les contrôles pèsent `/opt/app` dans
l'image et le socle au moment de la notation, et en dérivent ce qu'ils
acceptent.

LES CONTENEURS D'ESSAI SONT NOMMÉS ET RETIRÉS, et c'est une leçon payée dans un
lab voisin : `docker run --rm` rend la main avant que le moteur ait retiré le
conteneur, et la photo du cycle de validation voyait un conteneur anonyme déjà
condamné. `docker rm -f`, lui, est synchrone.
"""

from __future__ import annotations

import contextlib

import pytest

from conftest import lab_host, message

IMAGE = "appli:legere"
SOCLE = "lab-taille:1.0"
ATELIER = "/opt/lab-taille"
CONTEXTE = f"{ATELIER}/appli"
ATTENDUS = f"{ATELIER}/attendus.txt"
EMPREINTE = f"{ATELIER}/empreinte-attendue"
SITE = f"{ATELIER}/site"
CODE = f"{CONTEXTE}/main.sh"
UTILE = "/opt/app"
CATALOGUE = f"{UTILE}/catalogue.txt"
ESSAI = "dsoxlab-essai-taille"

# Ce que les couches ajoutées au socle peuvent peser, rapporté à ce que
# `/opt/app` contient. La bonne écriture est à 1,0 ; le fichier porté deux fois
# est à 2,0. La marge sépare deux mondes, elle ne départage pas des cas limites.
MARGE = 1.3
# Un fichier de plus dans /opt/app n'est refusé qu'au-delà de ce poids : un
# Dockerfile ou un .dockerignore copié par `COPY .` ne pèse rien, une copie du
# catalogue pèse des dizaines de mégaoctets.
LOURD = 100 * 1000

TARGET_HOST = "docker.lab"


@pytest.fixture(scope="module")
def host():
    """L'hôte du lab, joint par SSH à travers l'inventaire de dsoxlab.

    Sans cette fixture, pytest-testinfra en fournit une par défaut dont le
    backend est `local` : les tests tourneraient sur la machine de celui qui
    les lance, rendraient un verdict sur le mauvais système, et pourraient le
    modifier.
    """
    return lab_host(TARGET_HOST)


def _image_absente(host, nom: str = IMAGE) -> bool:
    return host.run("docker image inspect %s", nom).rc != 0


def _exiger_image(host) -> None:
    if _image_absente(host):
        pytest.fail(message(
            en=f"image `{IMAGE}` does not exist. Building it is part of the "
               f"mission: the context is in {CONTEXTE}.",
            fr=f"l'image `{IMAGE}` n'existe pas. La construire fait partie de "
               f"la mission : le contexte est dans {CONTEXTE}.",
        ))


def _lancer(host, gabarit: str, *params):
    res = host.run(f"docker run --rm --name {ESSAI} " + gabarit, *params)
    host.run("docker rm -f %s", ESSAI)
    return res


def _lire(host, chemin: str) -> str:
    fichier = host.file(chemin)
    if not fichier.exists:
        return ""
    return fichier.content_string.strip()


def _couches(host, nom: str) -> list[str]:
    """Les empreintes des couches d'une image, dans l'ordre.

    LE FORMAT PASSE PAR UN PARAMÈTRE, ET C'EST OBLIGATOIRE : il contient des
    espaces, et une commande qui le porterait en clair serait découpée par le
    shell en plusieurs arguments. Mesuré le 2026-10-30, docker recevait alors
    un format tronqué et rendait une sortie vide, ce qui faisait SAUTER ce
    contrôle au lieu de le jouer. Les `%s` de testinfra, eux, sont quotés.
    """
    res = host.run(
        "docker image inspect %s --format %s",
        nom,
        "{{range .RootFS.Layers}}{{println .}}{{end}}",
    )
    return [c.strip() for c in res.stdout.splitlines() if c.strip()]


def _octets(texte: str) -> int | None:
    """« 24.3MB » en octets. Les unités du moteur sont décimales."""
    facteurs = {"B": 1, "kB": 10**3, "KB": 10**3, "MB": 10**6, "GB": 10**9, "TB": 10**12}
    for unite in ("TB", "GB", "MB", "kB", "KB", "B"):
        if texte.endswith(unite):
            with contextlib.suppress(ValueError):
                return int(float(texte[: -len(unite)]) * facteurs[unite])
            return None
    return None


def _historique(host, nom: str) -> list[tuple[int, str]]:
    """Les couches d'une image, de la plus récente à la plus ancienne.

    `docker history` ne rend pas d'octets : il affiche « 24.3MB », « 311B »,
    « 0B ». Chaque ligne donne la taille puis l'instruction qui l'a produite,
    séparées par une tabulation.
    """
    res = host.run(
        "docker history --no-trunc --format %s %s",
        "{{.Size}}\t{{.CreatedBy}}",
        nom,
    )
    lignes = []
    for brute in res.stdout.splitlines():
        taille, _, instruction = brute.partition("\t")
        octets = _octets(taille.strip())
        if octets is not None:
            lignes.append((octets, instruction.strip()))
    return lignes


def _poids_de(host, chemin: str) -> int:
    """Ce qu'un chemin occupe DANS l'image, en octets."""
    res = _lancer(host, "--entrypoint du %s -sk %s", IMAGE, chemin)
    try:
        return int(res.stdout.split()[0]) * 1024
    except (IndexError, ValueError):
        return 0


def _instruction_courte(instruction: str) -> str:
    texte = instruction.replace("/bin/sh -c ", "").replace("# buildkit", "").strip()
    return texte[:70]


def test_l_image_sert_le_catalogue_du_site(host) -> None:
    """L'image imprime son jeton, et porte le catalogue adapté au site.

    CE CONTRÔLE EXISTE POUR UNE RAISON PRÉCISE : le moyen le plus rapide
    d'alléger cette image est de ne plus adapter le catalogue, ou de ne plus le
    copier. L'empreinte est calculée par ce contrôle, dans l'image : celle que
    le setup a relevée après l'adaptation au site, sur le catalogue de départ.
    """
    _exiger_image(host)
    source = _lire(host, CODE)
    jetons = [m for m in source.split() if m.startswith("jeton-")]
    attendue = _lire(host, EMPREINTE)
    site = _lire(host, SITE)
    if not jetons or not attendue or not site:
        pytest.skip(message(
            en=f"{CODE}, {EMPREINTE} or {SITE} is missing: the setup did not "
               "finish",
            fr=f"{CODE}, {EMPREINTE} ou {SITE} est absent : le setup n'a pas "
               "abouti",
        ))

    lance = _lancer(host, "%s", IMAGE)
    assert jetons[0] in lance.stdout, message(
        en=f"`{IMAGE}` does not print the token its source carries.\n"
           f"  printed: {lance.stdout.strip()[:160] or '(nothing)'}\n"
           "So the image does not carry the current code.",
        fr=f"`{IMAGE}` n'imprime pas le jeton que porte son source.\n"
           f"  imprimé : {lance.stdout.strip()[:160] or '(rien)'}\n"
           "L'image ne porte donc pas le code courant.",
    )

    calcul = _lancer(host, "--entrypoint sha256sum %s %s", IMAGE, CATALOGUE)
    reelle = calcul.stdout.split()[0] if calcul.stdout.split() else ""
    assert reelle == attendue, message(
        en=f"`{IMAGE}` does not carry the catalogue adapted to the site "
           f"`{site}`.\n"
           f"  expected fingerprint: {attendue}\n"
           f"  found: {reelle or '(no ' + CATALOGUE + ')'}\n"
           "The catalogue is what the application serves: it stays, and every "
           "`@@SITE@@` marker must carry the site name, as the starting "
           "Dockerfile does.",
        fr=f"`{IMAGE}` ne porte pas le catalogue adapté au site `{site}`.\n"
           f"  empreinte attendue : {attendue}\n"
           f"  trouvée : {reelle or '(pas de ' + CATALOGUE + ')'}\n"
           "Le catalogue est ce que l'application sert : il reste, et chaque "
           "marque `@@SITE@@` doit porter le nom du site, comme le fait le "
           "Dockerfile de départ.",
    )


def test_l_image_ne_porte_que_ce_que_l_application_lit(host) -> None:
    """Aucune copie du catalogue ne part avec l'image.

    `COPY .` prend tout le contexte, et le contexte porte
    `catalogue.txt.orig`, laissé par une édition. Dans le conteneur, il se voit,
    mais personne ne le cherche : l'application ne le lit jamais.

    UN FICHIER LÉGER EST TOLÉRÉ. Le Dockerfile ou un `.dockerignore` copiés par
    `COPY .` ne pèsent rien ; ce contrôle vise ce qui pèse.
    """
    _exiger_image(host)
    attendus = set(_lire(host, ATTENDUS).split())
    if not attendus:
        pytest.skip(message(
            en=f"{ATTENDUS} is empty or missing: the setup did not finish",
            fr=f"{ATTENDUS} est vide ou absent : le setup n'a pas abouti",
        ))
    liste = _lancer(
        host, "--entrypoint find %s %s -type f -size +%sc", IMAGE, UTILE, str(LOURD),
    )
    lourds = sorted(
        ligne.strip() for ligne in liste.stdout.splitlines()
        if ligne.strip() and ligne.strip().removeprefix(UTILE + "/") not in attendus
    )
    assert not lourds, message(
        en=f"`{IMAGE}` carries files the application never reads:\n"
           + "".join(f"  {f}\n" for f in lourds)
           + f"Only {', '.join(sorted(attendus))} are read. `COPY .` takes the "
           "whole context, as it is on the day of the build.",
        fr=f"`{IMAGE}` porte des fichiers que l'application ne lit jamais :\n"
           + "".join(f"  {f}\n" for f in lourds)
           + f"Seuls {', '.join(sorted(attendus))} sont lus. `COPY .` prend "
           "tout le contexte, tel qu'il est le jour de la construction.",
    )


def test_aucun_fichier_n_est_porte_deux_fois(host) -> None:
    """Les couches ajoutées au socle pèsent ce que `/opt/app` contient.

    LE CONTENEUR NE MONTRE RIEN. Le catalogue n'y est visible qu'une fois, au
    bon site. Mais une couche qui MODIFIE un fichier l'enregistre en entier :
    le `RUN sed -i` du départ ajoute une seconde copie du catalogue pour une
    ligne changée, et cette copie part avec l'image.

    LA RÉFÉRENCE EST CE QUE L'IMAGE CONTIENT, pas ce qu'elle devrait contenir.
    Une copie de sauvegarde visible dans `/opt/app` compte donc dans la
    référence : c'est le contrôle précédent qui la refuse, et celui-ci ne voit
    que ce qui est porté sans être visible.
    """
    _exiger_image(host)
    utile = _poids_de(host, UTILE)
    assert utile > 0, message(
        en=f"{UTILE} could not be weighed inside `{IMAGE}`.\n"
           "It is what the expected size is derived from.",
        fr=f"{UTILE} n'a pas pu être pesé dans `{IMAGE}`.\n"
           "C'est de lui que la taille attendue est déduite.",
    )
    image = _historique(host, IMAGE)
    socle = _historique(host, SOCLE)
    if not image or not socle:
        pytest.skip(message(
            en=f"the layers of `{IMAGE}` or `{SOCLE}` could not be weighed",
            fr=f"les couches de `{IMAGE}` ou de `{SOCLE}` n'ont pas pu être "
               "pesées",
        ))
    ajoutees = image[: max(len(image) - len(socle), 0)]
    ajoute = sum(t for t, _ in ajoutees)
    plafond = int(utile * MARGE)
    grosses = [(t, i) for t, i in ajoutees if t > utile // 4]
    detail = "".join(
        f"  {t / 10**6:.1f} MB  {_instruction_courte(i)}\n" for t, i in grosses
    )
    detail_fr = "".join(
        f"  {t / 10**6:.1f} Mo  {_instruction_courte(i)}\n" for t, i in grosses
    )
    assert ajoute <= plafond, message(
        en=f"the layers added to `{SOCLE}` weigh {ajoute / 10**6:.1f} MB, "
           f"for {utile / 10**6:.1f} MB in {UTILE}.\n"
           f"The heavy layers:\n{detail}"
           "A layer that changes a file records the whole file again, even for "
           "one line. The container sees only the last version; the image "
           "ships both.",
        fr=f"les couches ajoutées à `{SOCLE}` pèsent {ajoute / 10**6:.1f} Mo, "
           f"pour {utile / 10**6:.1f} Mo dans {UTILE}.\n"
           f"Les couches lourdes :\n{detail_fr}"
           "Une couche qui modifie un fichier l'enregistre en entier, même pour "
           "une ligne. Le conteneur ne voit que la dernière version ; l'image "
           "emporte les deux.",
    )


def test_l_image_derive_toujours_du_socle(host) -> None:
    """La fausse bonne idée, et la raison pour laquelle elle est refusée.

    APLATIR L'IMAGE (`docker export | docker import`) range tout dans une seule
    couche, qui ne porte plus qu'une copie du catalogue. Le contrôle précédent
    serait vert.

    ET ELLE NE PARTAGE PLUS RIEN avec son socle. Les couches communes sont ce
    qui fait qu'un dépôt ne stocke le socle qu'une fois, et qu'un poste qui l'a
    déjà ne télécharge que la différence. Une image aplatie est stockée et
    transférée en entier, pour chaque variante.

    LE CONTRÔLE COMPARE DONC LES COUCHES : celles du socle doivent être le
    PRÉFIXE de celles de l'image.
    """
    _exiger_image(host)
    couches_socle = _couches(host, SOCLE)
    if not couches_socle:
        pytest.skip(message(
            en=f"the layers of `{SOCLE}` could not be read: the setup did not "
               "finish",
            fr=f"les couches de `{SOCLE}` n'ont pas pu être lues : le setup "
               "n'a pas abouti",
        ))
    couches_image = _couches(host, IMAGE)
    assert couches_image[: len(couches_socle)] == couches_socle, message(
        en=f"`{IMAGE}` no longer shares any layer with its base `{SOCLE}`.\n"
           f"  base: {len(couches_socle)} layers, image: "
           f"{len(couches_image)} layers\n"
           "Flattening an image does remove the second copy, and it takes away "
           "what makes a registry store the base only once, and a host that "
           "already has it download only the difference. A flattened image is "
           "stored and transferred in full, for every variant.\n"
           "The size is won in the instructions, not after the fact.",
        fr=f"`{IMAGE}` ne partage plus aucune couche avec son socle "
           f"`{SOCLE}`.\n"
           f"  socle : {len(couches_socle)} couches, image : "
           f"{len(couches_image)} couches\n"
           "Aplatir une image retire bien la seconde copie, et retire aussi ce "
           "qui fait qu'un dépôt ne stocke le socle qu'une fois, et qu'un poste "
           "qui l'a déjà ne télécharge que la différence. Une image aplatie "
           "est stockée et transférée en entier, pour chaque variante.\n"
           "La taille se gagne dans les instructions, pas après coup.",
    )
