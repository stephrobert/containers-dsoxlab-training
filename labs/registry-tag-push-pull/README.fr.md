# Publier une image et la récupérer

Une image construite ici n'existe que chez vous. Pour la partager, on la **publie** dans un registre.

Page associée : [Publier et récupérer une image de façon maîtrisée](https://www.stephane-robert.info/docs/conteneurs/registres/docker-hub/).

## 🔧 Avant de commencer

```bash
dsoxlab run registry-tag-push-pull
```

Le lab prépare ses fichiers dans `/opt/lab-registry-push`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗄️ 1. Lancer un registre d'essai

```bash
mkdir essai-registre
cd essai-registre
```

Tout se passe dans un dossier d'essai.

```bash
docker run -d --name essai-depot -p 127.0.0.1:5099:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

Un **registre** est le serveur où l'on publie les images. Celui-ci n'écoute que sur votre machine.

## 🏗️ 2. Construire une image

```bash
echo 'note du jour' > note.txt
```

L'image affiche une note.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY note.txt /note.txt
CMD cat /note.txt
```

```bash
docker build -q -t essai-note:1.0 .
```

```text
sha256:b85b20ecb4c148690220ad6a09f040874450be113103b92523aae7fc191b9412
```

## 🏷️ 3. Le nom dit où publier

```bash
docker tag essai-note:1.0 127.0.0.1:5099/essai/note:1.0
docker images 127.0.0.1:5099/essai/note
```

```text
IMAGE                           ID             DISK USAGE   CONTENT SIZE   EXTRA
127.0.0.1:5099/essai/note:1.0   b85b20ecb4c1         13MB         3.86MB
```

`docker tag` ajoute un second nom à la même image. La partie `127.0.0.1:5099` désigne le registre.

## 📤 4. Publier

```bash
docker push 127.0.0.1:5099/essai/note:1.0
```

```text
The push refers to repository [127.0.0.1:5099/essai/note]
8e4b07c70542: Pushed
44136fa355b3: Pushed
63451310c9ae: Pushed
7b229517ed22: Pushed
1.0: digest: sha256:b85b20ecb4c148690220ad6a09f040874450be113103b92523aae7fc191b9412 size: 855
```

La dernière ligne donne le **digest** : l'empreinte exacte de ce qui a été publié.

## 🔎 5. Vérifier côté registre

```bash
curl -s http://127.0.0.1:5099/v2/_catalog
curl -s http://127.0.0.1:5099/v2/essai/note/tags/list
```

```text
{"repositories":["essai/note"]}
{"name":"essai/note","tags":["1.0"]}
```

Le registre répond à des requêtes web. La première liste les dépôts, la seconde les tags. C'est la preuve que l'image est partie.

## 📦 6. Récupérer sans passer par Docker

```bash
skopeo copy -q --src-tls-verify=false docker://127.0.0.1:5099/essai/note:1.0 docker-archive:note.tar:essai-copie:1.0
ls -l note.tar
```

```text
-rw-r--r-- 1 ansible ansible 8722432 Dec  9 04:27 note.tar
```

`skopeo` copie une image sans le démon Docker : il ne peut donc pas tricher avec ce que votre machine a déjà. `--src-tls-verify=false` accepte ce registre sans chiffrement.

## ▶️ 7. Charger et lancer

```bash
docker load -i note.tar
docker run --rm --network none essai-copie:1.0
```

```text
Loaded image: essai-copie:1.0
note du jour
```

`--network none` coupe le réseau : tout vient bien de l'archive.

## 🧹 Nettoyage

```bash
docker rm -f essai-depot
docker rmi essai-note:1.0 127.0.0.1:5099/essai/note:1.0 essai-copie:1.0
cd
rm -r essai-registre
```

Le registre, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une image n'existe que sur votre machine, publiez-la.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge registry-tag-push-pull
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run registry-tag-push-pull
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check registry-tag-push-pull
```
