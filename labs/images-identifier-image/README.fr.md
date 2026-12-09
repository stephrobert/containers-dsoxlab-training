# Savoir quelle image tourne vraiment

Un tag est une étiquette qu'on peut déplacer. L'identifiant d'une image, lui, désigne un contenu précis.

Page associée : [Lire une image OCI et son identité](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/identite-d-une-image/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-identifier-image
```

Le lab prépare l'image `inventaire:1.0`. Elle sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🏗️ 1. Construire une image d'essai

```bash
mkdir essai-identite
cd essai-identite
```

Tout se passe dans un dossier d'essai.

`FROM` choisit l'image de départ, `RUN` exécute une commande pendant la construction.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN echo premiere > /version.txt
```

```bash
docker build -q -t essai-appli:1.0 .
```

```text
sha256:954f61e7a15d...
```

`-t` donne le nom et le tag, `.` dit que les fichiers sont dans le dossier courant. La sortie est l'identifiant de l'image.

## 🏷️ 2. Reconstruire sous le même tag

```bash
docker run -d --name essai-ancien essai-appli:1.0 sleep 600
sed -i 's/premiere/seconde/' Dockerfile
docker build -q -t essai-appli:1.0 .
```

```text
910c4f9f1459...
sha256:19d9226d34ae...
```

`sed -i` remplace un mot dans le fichier. Le tag est le même, l'identifiant a changé.

## 🕰️ 3. Le conteneur garde l'ancienne

```bash
docker exec essai-ancien cat /version.txt
docker run --rm essai-appli:1.0 cat /version.txt
```

```text
premiere
seconde
```

Même tag, deux contenus. Un conteneur reste sur l'image avec laquelle il a été créé.

```bash
docker ps --filter name=essai-ancien
```

```text
CONTAINER ID   IMAGE          COMMAND       CREATED         STATUS        PORTS     NAMES
910c4f9f1459   954f61e7a15d   "sleep 600"   2 seconds ago   Up 1 second             essai-ancien
```

La colonne `IMAGE` n'affiche plus le tag mais un identifiant : le tag désigne désormais autre chose.

## 🪪 4. Lire l'identifiant exact

```bash
docker images essai-appli
docker image inspect essai-appli:1.0
```

```text
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-appli:1.0   19d9226d34ae       12.9MB         3.86MB
        "Id": "sha256:19d9226d34ae...",
            "essai-appli:1.0"
            "essai-appli@sha256:19d9226d34ae..."
```

La ligne `Id` donne l'identifiant complet, qui commence par `sha256:`. On parle de **digest** : une empreinte calculée sur le contenu.

## 🌍 5. Le digest d'une image publiée

```bash
docker images --digests alpine
```

```text
REPOSITORY   TAG       DIGEST                                                                    IMAGE ID       CREATED       SIZE
alpine       <none>    sha256:f59abe656b69...   f59abe656b69   4 weeks ago   13MB
alpine       <none>    sha256:be2656061b53...   be2656061b53   6 weeks ago   13MB
```

Une image téléchargée a aussi le digest du registre. `image@sha256:...` désigne toujours le même contenu.

## 🧹 Nettoyage

```bash
docker rm -f essai-ancien
cd
rm -r essai-identite
docker rmi essai-appli:1.0
```

Le conteneur, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : le tag n'a pas bougé, le contenu oui.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-identifier-image
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-identifier-image
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-identifier-image
```
