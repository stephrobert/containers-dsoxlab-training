# Monter le socket en lecture seule ne protège pas

`:ro` empêche de modifier le **fichier** du socket. Cela n'empêche pas d'**envoyer des ordres** à travers lui.

Page associée : [Retirer les accès directs au moteur](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/retirer-les-acces-directs/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-socket-lecture-seule
```

Le lab prépare les conteneurs `dsoxlab-socket-readonly` et `dsoxlab-socket-temoin`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🎯 1. Une cible

```bash
docker pull -q curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93
```

On télécharge d'avance l'image de `curl`.

```bash
docker run -d --name essai-cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker ps --filter name=essai-cible
```

```text
829afa79216e...
CONTAINER ID   IMAGE           COMMAND       CREATED                  STATUS                  PORTS     NAMES
829afa79216e   alpine:3.24.3   "sleep 600"   Less than a second ago   Up Less than a second             essai-cible
```

## 💣 2. L'arrêter malgré le :ro

```bash
docker run --rm --user root -v /var/run/docker.sock:/var/run/docker.sock:ro curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -X POST --unix-socket /var/run/docker.sock http://localhost/containers/essai-cible/stop
```

`--unix-socket` fait parler `curl` au démon. `-X POST` envoie un ordre.

```bash
docker ps -a --filter name=essai-cible
```

```text
CONTAINER ID   IMAGE           COMMAND       CREATED          STATUS                                PORTS     NAMES
829afa79216e   alpine:3.24.3   "sleep 600"   11 seconds ago   Exited (137) Less than a second ago             essai-cible
```

La cible est arrêtée.

## 🔎 3. Repérer qui monte le socket

```bash
docker run -d --name essai-outil -v /var/run/docker.sock:/var/run/docker.sock:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-outil
```

```text
                "Source": "/var/run/docker.sock",
                "Destination": "/var/run/docker.sock",
                "RW": false,
```

Cherchez la rubrique `Mounts`. `RW: false` ne protège rien.

## 🧹 4. La correction : ne pas donner le socket

```bash
docker rm -f essai-outil
docker run -d --name essai-outil alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-outil ls /var/run/docker.sock
```

```text
essai-outil
23b58c3b8392...
ls: /var/run/docker.sock: No such file or directory
```

Un montage ne s'enlève pas d'un conteneur : on le supprime et on le recrée sans.

## 🕵️ 5. Il peut entrer par son dossier

```bash
docker run --rm -v /var/run:/hote:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls -l /hote/docker.sock
```

```text
srw-rw----    1 root     989              0 Dec  9 04:41 /hote/docker.sock
```

Monter le dossier parent donne aussi le socket. Vérifiez chaque montage.

## 🧹 Nettoyage

```bash
docker rm -f essai-cible essai-outil
```

Les conteneurs d'essai ont disparu.

## 🎯 Le challenge

À vous : constatez l'arrêt du témoin, puis retirez le pouvoir au conteneur.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-socket-lecture-seule
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-socket-lecture-seule
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-socket-lecture-seule
```
