# Construire en deux étapes

Les outils de fabrication n'ont rien à faire dans l'image livrée. Une première étape fabrique, la seconde ne garde que le résultat.

Page associée : [Séparer construction et exécution : le build multi-étapes](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/build-multi-etapes/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-build-multi-etapes
```

Le lab prépare un projet dans `/opt/lab-multietapes/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📁 1. Une seule étape

```bash
mkdir essai-etapes
cd essai-etapes
```

Tout se passe dans un dossier d'essai.

```bash
echo 'bonjour' > source.txt
```

Le fichier `/outil` imite un compilateur de 30 Mo. `tr` fabrique le produit.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN dd if=/dev/urandom of=/outil bs=1M count=30
COPY source.txt /
RUN tr a-z A-Z < /source.txt > /produit.txt
```

```bash
docker build -q -t essai-etapes:1 .
docker run --rm essai-etapes:1 cat /produit.txt
docker images essai-etapes
```

```text
sha256:552686d964ea...
BONJOUR
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-etapes:1   552686d964ea       75.9MB         35.3MB
```

## ✌️ 2. Deux étapes

`AS fabrique` nomme la première étape. `COPY --from` en retire uniquement le produit.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a AS fabrique
RUN dd if=/dev/urandom of=/outil bs=1M count=30
COPY source.txt /
RUN tr a-z A-Z < /source.txt > /produit.txt

FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --from=fabrique /produit.txt /produit.txt
```

```bash
docker build -q -t essai-etapes:2 .
docker run --rm essai-etapes:2 cat /produit.txt
docker images essai-etapes
```

```text
sha256:6a3d06dc4bbd...
BONJOUR
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-etapes:1   552686d964ea       75.9MB         35.3MB
essai-etapes:2   6a3d06dc4bbd       12.9MB         3.86MB
```

Même produit, 30 Mo de moins.

## 🔍 3. Vérifier l'absence de l'outil

```bash
docker run --rm essai-etapes:2 ls /outil
```

```text
ls: /outil: No such file or directory
```

## 🛠️ 4. Construire une seule étape

```bash
docker build -q --target fabrique -t essai-etapes:atelier .
docker run --rm essai-etapes:atelier ls -lh /outil
```

```text
sha256:ba6ab2999a62...
-rw-r--r--    1 root     root       30.0M Dec  8 23:09 /outil
```

`--target` s'arrête à l'étape nommée : pratique pour chercher une erreur de fabrication.

## 🧹 Nettoyage

```bash
cd
rm -r essai-etapes
docker rmi essai-etapes:1 essai-etapes:2 essai-etapes:atelier
```

Les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : retirer un outillage qu'aucun nettoyage n'enlève.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-build-multi-etapes
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-build-multi-etapes
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-build-multi-etapes
```
