# Garder les données quand le conteneur disparaît

Ce qu'un conteneur écrit chez lui disparaît avec lui. Vous allez le constater, puis ranger les données ailleurs, sur des objets d'essai.

Page associée : [Volumes Docker : conserver ses données et monter des fichiers](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Avant de commencer

```bash
dsoxlab run donnees-volumes-et-montages
```

Le lab prépare le conteneur `archive` et le volume `coffre-donnees`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 💨 1. Les données partent avec le conteneur

```bash
docker run -d --name essai-notes alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-notes sh -c 'echo bonjour > /tmp/note.txt'
docker exec essai-notes cat /tmp/note.txt
```

```text
3ba15cc2117e...
bonjour
```

```bash
docker rm -f essai-notes
docker run -d --name essai-notes alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-notes cat /tmp/note.txt
```

```text
essai-notes
131c344f6f6e...
cat: can't open '/tmp/note.txt': No such file or directory
```

Même nom, mais c'est un autre conteneur : le fichier n'existe plus.

## 📤 2. Sortir un fichier avant de supprimer

```bash
docker exec essai-notes sh -c 'echo important > /tmp/note.txt'
docker cp essai-notes:/tmp/note.txt ./note.txt
cat note.txt
```

```text
important
```

`docker cp` copie un fichier du conteneur vers la machine, ou dans l'autre sens. Faites-le **avant** de supprimer.

## 📦 3. Un volume nommé

```bash
docker volume create essai-coffre
docker rm -f essai-notes
docker run -d --name essai-notes -v essai-coffre:/donnees alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker cp note.txt essai-notes:/donnees/note.txt
```

```text
essai-coffre
essai-notes
ffec5a279bb3...
```

`-v essai-coffre:/donnees` branche le volume sur le dossier `/donnees` du conteneur.

```bash
docker rm -f essai-notes
docker run --rm -v essai-coffre:/donnees alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /donnees/note.txt
```

```text
essai-notes
important
```

Le conteneur a disparu, le fichier est toujours dans le volume. Un second conteneur, créé juste pour lire, le prouve.

## 🔗 4. Montrer un dossier de la machine

```bash
mkdir essai-config
echo 'langue=fr' > essai-config/app.conf
docker run --rm -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /etc/essai/app.conf
```

```text
langue=fr
```

Avec un chemin à gauche, c'est un **bind mount** : le conteneur voit le dossier de la machine. `$PWD` est le dossier où vous êtes.

```bash
docker run --rm -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /etc/essai/autre
```

```text
touch: /etc/essai/autre: Read-only file system
```

`:ro` (*read only*) interdit au conteneur d'y écrire.

## ⚡ 5. Un dossier en mémoire

```bash
docker run --rm --tmpfs /cache alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /cache/essai && df -h /cache'
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.9G      4.0K      4.9G   0% /cache
```

`--tmpfs` crée un dossier en mémoire vive. Il s'efface à l'arrêt : à réserver aux fichiers temporaires.

## 🪪 6. Lire les montages d'un conteneur

```bash
docker run -d --name essai-notes -v essai-coffre:/donnees -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker inspect essai-notes
```

```text
        "Name": "/essai-notes",
                "Type": "json-file",
                "Name": "no",
                    "Name": "overlayfs"
        "Mounts": [
                "Type": "volume",
                "Name": "essai-coffre",
                "Source": "/var/lib/docker/volumes/essai-coffre/_data",
                "Destination": "/donnees",
                "RW": true,
                "Type": "bind",
                "Source": "/home/ansible/essai-config",
                "Destination": "/etc/essai",
                "RW": false,
```

La partie `Mounts` de la fiche dit, pour chaque montage, son type, sa source, sa destination et s'il est en écriture (`RW`).

## 🧹 Nettoyage

```bash
docker rm -f essai-notes
docker volume rm essai-coffre
rm -r essai-config note.txt
```

Le conteneur, le volume et les fichiers d'essai ont disparu.

## 🎯 Le challenge

À vous : un service garde son historique au mauvais endroit. Sauvez-le avant tout.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge donnees-volumes-et-montages
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run donnees-volumes-et-montages
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check donnees-volumes-et-montages
```
