# Trouver quel conteneur remplit le disque

Une image est en lecture seule. Chaque conteneur ajoute par-dessus sa propre couche, où il écrit. Vous allez la peser et la vider.

Page associée : [Volumes Docker : conserver ses données et monter des fichiers](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/).

## 🔧 Avant de commencer

```bash
dsoxlab run internes-stockage-des-images
```

Le lab prépare les conteneurs `collecteur`, `indexeur` et `archiveur`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## ⚖️ 1. Peser les couches

```bash
docker run -d --name essai-sobre alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker run -d --name essai-bavard alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-bavard dd if=/dev/urandom of=/tmp/gros.bin bs=1M count=50
```

```text
d517dd734631...
dec0b2f6adec...
50+0 records in
50+0 records out
52428800 bytes (50.0MB) copied, 0.100655 seconds, 496.7MB/s
```

```bash
docker ps --size --filter name=essai-
```

```text
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                  PORTS     NAMES          SIZE
dec0b2f6adec   alpine:3.24.3   "sleep 3600"   Less than a second ago   Up Less than a second             essai-bavard   52.4MB (virtual 61.5MB)
d517dd734631   alpine:3.24.3   "sleep 3600"   1 second ago             Up Less than a second             essai-sobre    4.1kB (virtual 9.11MB)
```

La colonne `SIZE` donne d'abord ce que le conteneur a écrit. Entre parenthèses, la taille virtuelle ajoute celle de l'image.

## 🔍 2. Voir ce qui a été écrit

```bash
docker diff essai-bavard
```

```text
C /tmp
A /tmp/gros.bin
```

`A` signale un fichier ajouté, `C` un élément modifié.

```bash
docker exec essai-bavard du -h /tmp/gros.bin
```

```text
50.0M	/tmp/gros.bin
```

`du` dit la place réellement occupée sur le disque.

## 🎭 3. Une taille qui ment

```bash
docker exec essai-sobre truncate -s 500M /tmp/creux.bin
docker exec essai-sobre ls -lh /tmp/creux.bin
docker exec essai-sobre du -h /tmp/creux.bin
```

```text
-rw-r--r--    1 root     root      500.0M Dec  8 23:05 /tmp/creux.bin
0	/tmp/creux.bin
```

`ls` annonce 500 Mo, `du` zéro : ce fichier « creux » n'occupe rien. Pour chercher ce qui remplit un disque, fiez-vous à `du`.

## 🧽 4. Rendre la place sans recréer

```bash
docker exec essai-bavard rm /tmp/gros.bin
docker ps --size --filter name=essai-bavard
```

```text
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                  PORTS     NAMES          SIZE
dec0b2f6adec   alpine:3.24.3   "sleep 3600"   Less than a second ago   Up Less than a second             essai-bavard   8.19kB (virtual 9.11MB)
```

Supprimer le fichier dans le conteneur suffit. Le conteneur n'a pas été recréé.

## 🗄️ 5. La vue d'ensemble

```bash
docker system df
```

```text
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          13        2         3.121GB   1.634GB (52%)
Containers      11        2         17.02MB   17.01MB (99%)
Local Volumes   10        9         9.08GB    0B (0%)
Build Cache     56        0         290.1MB   473.3kB
```

Images, conteneurs, volumes et cache de construction : `RECLAIMABLE` indique ce qui pourrait être récupéré.

## 🧹 Nettoyage

```bash
docker rm -f essai-sobre essai-bavard
```

Les conteneurs d'essai ont disparu, et leurs fichiers avec eux.

## 🎯 Le challenge

À vous : un des trois conteneurs remplit le disque.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge internes-stockage-des-images
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run internes-stockage-des-images
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check internes-stockage-des-images
```
