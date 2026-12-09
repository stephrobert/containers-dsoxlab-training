# Le cycle de vie : redémarrer n'est pas recréer

Un conteneur passe par plusieurs états : en marche, en pause, arrêté. Ce cours vous
fait passer de l'un à l'autre, et montre ce que le conteneur garde.

Page associée : [Cycle de vie, PID 1 et arrêt propre](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-cycle-de-vie
```

Vous êtes connecté à `docker.lab`. Vous travaillez sur des conteneurs `essai-`. Ne touchez pas aux autres : ils servent au challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## ▶️ 1. Lancer un conteneur qui reste en marche

```bash
docker run -d --name essai-note alpine:3.24 sleep 600
```

`-d` le lance en arrière-plan, `--name` lui donne un nom, `sleep 600` le garde en
marche dix minutes. La première fois, Docker télécharge l'image.

Écrivez un fichier dans ce conteneur. `docker exec` lance une commande **dedans** :

```bash
docker exec essai-note touch /note.txt
```

## ⏹️ 2. Arrêter

```bash
docker stop essai-note
docker ps -a --filter name=essai-
```

```text
CONTAINER ID   IMAGE         COMMAND       CREATED          STATUS                                PORTS     NAMES
4901bc3af286   alpine:3.24   "sleep 600"   10 seconds ago   Exited (137) Less than a second ago             essai-note
```

L'arrêt prend une dizaine de secondes : `sleep` ignore la demande et Docker finit par
le forcer, d'où le code `137`. Le conteneur est arrêté, mais **il existe toujours**.
Vous ne pouvez plus y lancer de commande :

```bash
docker exec essai-note ls /note.txt
```

```text
Error response from daemon: container 4901bc3af286... is not running
```

## 🔁 3. Redémarrer

```bash
docker start essai-note
docker exec essai-note ls /note.txt
```

```text
essai-note
/note.txt
```

Le fichier est là : `docker start` relance **le même** conteneur. `docker run`, lui,
en crée toujours un neuf, sans votre fichier.

## ⏸️ 4. Mettre en pause

```bash
docker pause essai-note
docker ps --filter name=essai-
```

```text
CONTAINER ID   IMAGE         COMMAND       CREATED          STATUS                           PORTS     NAMES
4901bc3af286   alpine:3.24   "sleep 600"   10 seconds ago   Up Less than a second (Paused)             essai-note
```

En pause, les processus sont figés : ils ne sont ni arrêtés ni perdus. Pour reprendre :

```bash
docker unpause essai-note
```

## 🔢 5. Lire le code de sortie

Quand sa commande finit, le conteneur garde son **code de sortie**. `0` veut dire
« sans erreur ». Ici, on demande au shell de sortir avec le code `3` :

```bash
docker run --name essai-fin alpine:3.24 sh -c 'exit 3'
docker ps -a --filter name=essai-fin
```

```text
CONTAINER ID   IMAGE         COMMAND            CREATED        STATUS                              PORTS     NAMES
b6981b820181   alpine:3.24   "sh -c 'exit 3'"   1 second ago   Exited (3) Less than a second ago             essai-fin
```

## 🧹 Nettoyage

`-f` supprime même un conteneur en marche. Utilisez-le seulement sur ce que vous
venez de créer.

```bash
docker rm -f essai-note essai-fin
docker rmi alpine:3.24
```

## 🎯 Le challenge

À vous : remettre un conteneur en marche sans le recréer, en mettre un en pause, et
en terminer un avec un code imposé.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-cycle-de-vie
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-cycle-de-vie
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-cycle-de-vie
```
