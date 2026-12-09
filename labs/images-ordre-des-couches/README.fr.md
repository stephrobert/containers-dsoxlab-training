# Ordonner un Dockerfile pour garder le cache

Docker réutilise une étape tant que rien n'a changé avant elle. L'ordre des lignes décide donc du temps de construction.

Page associée : [Dockerfile : les bonnes pratiques](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-ordre-des-couches
```

Le lab prépare un projet dans `/opt/lab-couches/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📁 1. Un petit projet

```bash
mkdir essai-couches
cd essai-couches
```

Tout se passe dans un dossier d'essai.

```bash
date +%N > besoins.txt
date +%N > code.sh
```

`date +%N` écrit un nombre différent à chaque fois : cela imite une modification.

`COPY . /app` copie tout le dossier. `sleep 5` imite une installation longue.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY . /app
RUN sleep 5 && echo installation faite
```

## 🐌 2. Constater le problème

```bash
docker build --progress=plain -t essai-couches:1 .
```

```text
#5 [1/3] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/3] COPY . /app
#7 [3/3] RUN sleep 5 && echo installation faite
#7 5.171 installation faite
#7 DONE 5.2s
```

`--progress=plain` affiche chaque étape.

```bash
date +%N > code.sh
docker build --progress=plain -t essai-couches:1 .
```

```text
#5 [1/3] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/3] COPY . /app
#7 [3/3] RUN sleep 5 && echo installation faite
#7 5.153 installation faite
#7 DONE 5.2s
```

Seul le code a changé, et l'installation se rejoue : elle vient après le `COPY` de tout le dossier.

## 🔀 3. Changer l'ordre

Copiez d'abord ce qui change rarement, installez, puis copiez le code.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY besoins.txt /app/
RUN sleep 5 && echo installation faite
COPY code.sh /app/
```

```bash
docker build --progress=plain -t essai-couches:2 .
```

```text
#5 [1/4] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/4] COPY besoins.txt /app/
#7 [3/4] RUN sleep 5 && echo installation faite
#7 5.145 installation faite
#7 DONE 5.2s
#8 [4/4] COPY code.sh /app/
```

## 🚀 4. Le cache fonctionne

```bash
date +%N > code.sh
docker build --progress=plain -t essai-couches:2 .
```

```text
#5 [1/4] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#6 [2/4] COPY besoins.txt /app/
#6 CACHED
#7 [3/4] RUN sleep 5 && echo installation faite
#7 CACHED
#8 [4/4] COPY code.sh /app/
```

`CACHED` devant l'installation : elle n'est pas rejouée. Seule la copie du code l'est.

## 📚 5. Voir les couches

```bash
docker history essai-couches:2
```

```text
IMAGE          CREATED                  CREATED BY                                      SIZE      COMMENT
4bb12d3419c8   Less than a second ago   COPY code.sh /app/ # buildkit                   12.3kB    buildkit.dockerfile.v0
<missing>      1 second ago             RUN /bin/sh -c sleep 5 && echo installation …   4.1kB     buildkit.dockerfile.v0
<missing>      6 seconds ago            COPY besoins.txt /app/ # buildkit               12.3kB    buildkit.dockerfile.v0
<missing>      6 weeks ago              CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago              ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

Chaque ligne est une couche, la plus récente en haut.

## 🧹 Nettoyage

```bash
cd
rm -r essai-couches
docker rmi essai-couches:1 essai-couches:2
```

Les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une construction rejoue tout à chaque modification.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-ordre-des-couches
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-ordre-des-couches
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-ordre-des-couches
```
