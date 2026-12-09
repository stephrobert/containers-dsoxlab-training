# ENTRYPOINT et CMD : que remplacent vos arguments ?

Deux lignes d'un `Dockerfile` décident de ce qu'un conteneur lance. Vous allez
construire deux petites images et voir la différence.

Page associée : [Lancer un conteneur et choisir ce qu'il exécute](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-entrypoint-et-cmd
```

Vous êtes connecté à `docker.lab`. Pendant le cours, ne touchez pas à `img-cmd` et `img-entrypoint` : c'est pour le challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## 📁 Préparer un dossier

```bash
mkdir ~/essai-commande
cd ~/essai-commande
```

## 🧾 1. Une image avec `CMD`

Un `Dockerfile` est la recette d'une image. `CMD` dit quoi lancer par défaut.

```bash
nano Dockerfile
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
FROM alpine:3.24
CMD ["echo", "bonjour"]
```

Construisez l'image : `-t` lui donne un nom, le point désigne le dossier courant.

```bash
docker build -t essai-cmd .
docker run --rm essai-cmd
```

```text
bonjour
```

`--rm` supprime le conteneur dès qu'il a fini. Ajoutez maintenant un mot après le nom
de l'image :

```bash
docker run --rm essai-cmd date
```

```text
Tue Dec  8 20:04:45 UTC 2026
```

`date` a **remplacé** tout le `CMD`. Ce que vous écrivez là est une commande :

```bash
docker run --rm essai-cmd salut
```

```text
... exec: "salut": executable file not found in $PATH
```

## 🚪 2. Une image avec `ENTRYPOINT`

Remplacez le contenu du `Dockerfile` :

```bash
nano Dockerfile
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
FROM alpine:3.24
ENTRYPOINT ["echo", "message :"]
CMD ["bonjour"]
```

```bash
docker build -t essai-entree .
docker run --rm essai-entree
```

```text
message : bonjour
```

```bash
docker run --rm essai-entree salut
```

```text
message : salut
```

L'`ENTRYPOINT` reste. Votre mot remplace seulement le `CMD`, et devient son argument.

## 🔓 3. Remplacer l'`ENTRYPOINT`

Il faut l'option `--entrypoint`, placée **avant** le nom de l'image :

```bash
docker run --rm --entrypoint date essai-entree
```

```text
Tue Dec  8 20:04:47 UTC 2026
```

## 🔎 4. Lire ce qu'une image déclare

```bash
docker image inspect essai-entree --format '{{.Config.Entrypoint}} {{.Config.Cmd}}'
```

```text
[echo message :] [bonjour]
```

## 🧹 Nettoyage

```bash
docker rmi essai-cmd essai-entree
cd ~
rm -r ~/essai-commande
```

## 🎯 Le challenge

À vous : produire quatre conteneurs qui montrent chacun une règle.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-entrypoint-et-cmd
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-entrypoint-et-cmd
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-entrypoint-et-cmd
```
