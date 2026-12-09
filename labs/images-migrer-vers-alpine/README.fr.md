# Passer à une image de base plus petite

Alpine est bien plus petite que Debian, mais ce ne sont pas les mêmes outils. Vous allez voir ce qui casse.

Page associée : [Choisir une image de base](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/choisir-une-image-de-base/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-migrer-vers-alpine
```

Le lab prépare un projet dans `/opt/lab-migration/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## ⚖️ 1. Comparer deux bases

```bash
docker pull -q alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
docker pull -q debian:trixie-slim
docker images debian
docker images alpine
```

```text
docker.io/library/alpine:3.24.3@sha256:be2656061b53...
docker.io/library/debian:trixie-slim
IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
debian:trixie-slim   8aa5a7bf5a19        119MB         31.8MB
IMAGE                                                                            ID             DISK USAGE   CONTENT SIZE   EXTRA
alpine@sha256:be2656061b53...   be2656061b53         13MB         3.94MB
alpine@sha256:f59abe656b69...   f59abe656b69         13MB         3.94MB
```

Regardez la colonne de taille.

## 📜 2. Un script écrit pour bash

```bash
mkdir essai-base
cd essai-base
```

Tout se passe dans un dossier d'essai.

Ce script utilise un tableau, une particularité de `bash`.

```bash
nano salut.sh
```

```bash
#!/bin/bash
noms=(Ana Ben)
echo "bonjour ${noms[0]}"
```

`CMD` donne la commande lancée au démarrage.

```bash
nano Dockerfile
```

```dockerfile
FROM debian:trixie-slim
COPY --chmod=755 salut.sh /salut.sh
CMD ["/salut.sh"]
```

```bash
docker build -q -t essai-base:debian .
docker run --rm essai-base:debian
```

```text
sha256:403f26dce21c...
bonjour Ana
```

## 💥 3. Changer seulement FROM

```bash
sed -i 's|^FROM .*|FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a|' Dockerfile
docker build -q -t essai-base:alpine .
docker run --rm essai-base:alpine
```

```text
sha256:4111b5ba2993...
exec /salut.sh: no such file or directory
```

Le message accuse `/salut.sh`, qui est bien là. C'est `/bin/bash`, cité à sa première ligne, qui manque dans Alpine.

## 🔧 4. Écrire pour sh

Alpine fournit `sh`. On évite les tableaux.

```bash
nano salut.sh
```

```sh
#!/bin/sh
set -- Ana Ben
echo "bonjour $1"
```

```bash
docker build -q -t essai-base:alpine .
docker run --rm essai-base:alpine
```

```text
sha256:2741299b2449...
bonjour Ana
```

## 📏 5. Mesurer le gain

```bash
docker images essai-base
```

```text
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-base:alpine   2741299b2449         13MB         3.86MB
essai-base:debian   403f26dce21c        118MB         29.8MB
```

Le même résultat, pour une image bien plus petite.

## 🧹 Nettoyage

```bash
cd
rm -r essai-base
docker rmi essai-base:debian essai-base:alpine debian:trixie-slim
```

Les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : alléger une image sans changer son résultat.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-migrer-vers-alpine
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-migrer-vers-alpine
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-migrer-vers-alpine
```
