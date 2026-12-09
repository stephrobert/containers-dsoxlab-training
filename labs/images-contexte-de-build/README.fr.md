# Ce que Docker voit pendant la construction

Le **contexte** est le dossier envoyé à Docker. Ce qui n'y est pas n'existe pas pour lui, et ce qui y est peut finir dans l'image.

Page associée : [Écrire un Dockerfile](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/ecrire-dockerfile/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-contexte-de-build
```

Le lab prépare un dépôt dans `/opt/lab-contexte/depot`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📁 1. Un fichier hors du dossier

```bash
mkdir essai-contexte
cd essai-contexte
```

Tout se passe dans un dossier d'essai.

```bash
mkdir appli commun
echo '2.1' > commun/version.txt
```

L'image veut un fichier rangé à côté du dossier `appli`.

```bash
nano appli/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY commun/version.txt /version.txt
```

```bash
docker build -q -t essai-contexte:1 appli
```

```text
Dockerfile:2
--------------------
   1 |     FROM alpine:3.24.3@sha256:be2656061b53...
   2 | >>> COPY commun/version.txt /version.txt
   3 |
--------------------
ERROR: failed to build: failed to solve: failed to compute cache key: failed to calculate checksum of ref s2ctws82spvpobxp09n21r5rt::i2bh3d6uz8t9hcn9kyvedgggb: "/commun/version.txt": not found
```

Le contexte est `appli` : Docker ne voit pas `commun`, même si le fichier existe.

## 🔭 2. Élargir le contexte

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:1 .
docker run --rm essai-contexte:1 cat /version.txt
```

```text
sha256:2e5bdff17a60...
2.1
```

`-f` désigne le Dockerfile, et le dernier argument le contexte : ici tout le dossier courant.

## 🕳️ 3. Ce qui part sans qu'on le veuille

```bash
mkdir secrets
echo 'mot-de-passe' > secrets/jeton
```

`COPY .` prend tout le contexte.

```bash
nano appli/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY . /tout
```

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:2 .
docker run --rm essai-contexte:2 find /tout -type f
```

```text
sha256:adc101cf2522...
/tout/commun/version.txt
/tout/secrets/jeton
/tout/appli/Dockerfile
```

Le jeton est dans l'image : quiconque la reçoit peut le lire.

## 🙈 4. Exclure avec .dockerignore

Ce fichier, à la racine du contexte, liste ce que Docker ne doit pas recevoir.

```bash
nano .dockerignore
```

```text
secrets
```

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:2 .
docker run --rm essai-contexte:2 find /tout -type f
```

```text
sha256:6ea7d88af9e6...
/tout/commun/version.txt
/tout/.dockerignore
/tout/appli/Dockerfile
```

`secrets` n'est plus envoyé.

## 🧹 Nettoyage

```bash
cd
rm -r essai-contexte
docker rmi essai-contexte:1 essai-contexte:2
```

Les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une construction échoue sur un fichier qui existe.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-contexte-de-build
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-contexte-de-build
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-contexte-de-build
```
