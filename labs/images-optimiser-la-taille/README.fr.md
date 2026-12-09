# Trouver où partent les mégaoctets

Chaque instruction ajoute une couche, et une couche ne s'efface pas. Modifier ou supprimer un fichier plus tard ne rend pas la place.

Page associée : [Inspecter et réduire une image Docker sans la casser](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/optimiser-taille-image/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-optimiser-la-taille
```

Le lab prépare un projet dans `/opt/lab-taille/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📁 1. Une image qui grossit

```bash
mkdir essai-taille
cd essai-taille
```

Tout se passe dans un dossier d'essai.

```bash
dd if=/dev/urandom of=donnees.bin bs=1M count=20
```

```text
20+0 records in
20+0 records out
20971520 bytes (21 MB, 20 MiB) copied, 0.0419295 s, 500 MB/s
```

On copie 20 Mo, puis on change seulement les droits du fichier.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY donnees.bin /app/
RUN chmod 600 /app/donnees.bin
```

```bash
docker build -q -t essai-taille:1 .
docker history essai-taille:1
```

```text
sha256:f22c13642608...
IMAGE          CREATED        CREATED BY                                      SIZE      COMMENT
f22c13642608   1 second ago   RUN /bin/sh -c chmod 600 /app/donnees.bin # …   21MB      buildkit.dockerfile.v0
<missing>      1 second ago   COPY donnees.bin /app/ # buildkit               21MB      buildkit.dockerfile.v0
<missing>      6 weeks ago    CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago    ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

`COPY` pèse 20 Mo, et `chmod` autant : modifier un fichier le recopie dans la nouvelle couche.

## 🎯 2. Faire le travail à la copie

`--chmod` règle les droits pendant la copie.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --chmod=600 donnees.bin /app/
```

```bash
docker build -q -t essai-taille:2 .
docker images essai-taille
```

```text
sha256:79b4e03b950b...
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-taille:1   f22c13642608       96.9MB         45.8MB
essai-taille:2   79b4e03b950b       54.9MB         24.8MB
```

La seconde image est bien plus petite : la couche de 21 Mo du `chmod` a disparu.

## 🗑️ 3. Supprimer plus tard ne sert à rien

On copie puis on supprime.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY donnees.bin /tmp/
RUN rm /tmp/donnees.bin
```

```bash
docker build -q -t essai-taille:3 .
docker run --rm essai-taille:3 ls /tmp
docker history essai-taille:3
```

```text
sha256:6a686dcdbf01...
IMAGE          CREATED        CREATED BY                                      SIZE      COMMENT
6a686dcdbf01   1 second ago   RUN /bin/sh -c rm /tmp/donnees.bin # buildkit   8.19kB    buildkit.dockerfile.v0
<missing>      1 second ago   COPY donnees.bin /tmp/ # buildkit               21MB      buildkit.dockerfile.v0
<missing>      6 weeks ago    CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago    ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

Le fichier a disparu du conteneur, mais la couche `COPY` pèse toujours 20 Mo.

## 📏 4. Comparer

```bash
docker images essai-taille
```

```text
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-taille:1   f22c13642608       96.9MB         45.8MB
essai-taille:2   79b4e03b950b       54.9MB         24.8MB
essai-taille:3   6a686dcdbf01       54.9MB         24.8MB
```

Mesurez toujours avant et après.

## 🧹 Nettoyage

```bash
cd
rm -r essai-taille
docker rmi essai-taille:1 essai-taille:2 essai-taille:3
```

Les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une image porte son contenu plusieurs fois.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-optimiser-la-taille
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-optimiser-la-taille
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-optimiser-la-taille
```
