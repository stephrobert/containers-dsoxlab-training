# Garder un cache d'un build à l'autre

Un **montage de cache** est un dossier qui reste d'un build à l'autre et qui n'entre jamais dans l'image. On y range ce qu'on ne veut pas retélécharger.

Page associée : [Dockerfile : les bonnes pratiques](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/).

## 🔧 Avant de commencer

```bash
dsoxlab run buildkit-cache-monte
```

Le lab prépare un projet dans `/opt/lab-buildkit-cache`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗄️ 1. Déclarer un cache

```bash
mkdir essai-montage
cd essai-montage
```

Tout se passe dans un dossier d'essai.

`target` est le dossier vu par la commande, `id` le nom du cache. Le montage ne vaut que pour ce `RUN`. La commande ajoute une ligne à un journal, puis l'affiche.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
ARG VERSION
RUN --mount=type=cache,id=essai-paquets,target=/reserve \
    echo $VERSION >> /reserve/journal.txt && cat /reserve/journal.txt
```

## 🥇 2. Premier build

```bash
docker build --progress=plain --build-arg VERSION=un -t essai-montage:1 .
```

```text
#5 0.191 un
```

`--build-arg` donne une valeur à `ARG VERSION`.

## 🥈 3. Second build : le cache est toujours là

```bash
docker build --progress=plain --build-arg VERSION=deux -t essai-montage:2 .
```

```text
#5 0.167 un
#5 0.167 deux
```

La valeur a changé, donc le `RUN` rejoue. Il retrouve la ligne du premier build.

## 🕳️ 4. L'image ne le contient pas

```bash
docker run --rm essai-montage:2 ls /reserve
```

```text
ls: /reserve: No such file or directory
```

Le dossier n'existe même pas : ce qui est dans un cache reste en dehors de l'image.

## 🤝 5. Le retrouver depuis un autre Dockerfile

Même `id`, autre chemin.

```bash
nano Dockerfile.autre
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN --mount=type=cache,id=essai-paquets,target=/ailleurs cat /ailleurs/journal.txt
```

```bash
docker build --progress=plain --no-cache-filter=stage-0 -f Dockerfile.autre -t essai-montage:3 .
```

```text
#5 0.169 un
#5 0.169 deux
```

C'est bien le même contenu. `--no-cache-filter` force cette étape à rejouer sans toucher au montage.

## ⚠️ 6. Un cache n'est pas une sauvegarde

```bash
docker buildx du --filter type=exec.cachemount
```

```text
ID                           RECLAIMABLE   SIZE      LAST ACCESSED
pdc7q1ca7pedikf1r3sl47dbl*   true          8.192kB   Less than a second ago
```

Voici l'espace pris par les montages de cache. Un nettoyage de Docker peut les vider à tout moment : un build doit réussir avec un cache vide.

## 🧹 Nettoyage

```bash
cd
rm -r essai-montage
docker rmi essai-montage:1 essai-montage:2 essai-montage:3
```

Les images et le dossier d'essai ont disparu. Le petit cache `essai-paquets` reste dans Docker, sans gêner.

## 🎯 Le challenge

À vous : la dépendance ne doit plus être réinstallée à chaque changement de source.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge buildkit-cache-monte
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run buildkit-cache-monte
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check buildkit-cache-monte
```
