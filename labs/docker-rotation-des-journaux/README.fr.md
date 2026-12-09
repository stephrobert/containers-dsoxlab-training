# Limiter la taille des journaux d'un conteneur

Tout ce qu'un conteneur affiche est gardé sur le disque. La **rotation** découpe le journal en fichiers et jette les plus anciens.

Page associée : [Faire tourner les journaux, et reprendre du disque](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/journaux-et-espace-disque/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-rotation-des-journaux
```

Le lab prépare ses objets sur `docker.lab`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗣️ 1. Un conteneur bavard, avec une limite

```bash
docker run -d --name essai-borne --log-opt max-size=5k --log-opt max-file=2 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'seq 1 4000; sleep 600'
sleep 2
```

```text
60a06aa7dbf9...
```

`seq 1 4000` affiche 4000 lignes. `max-size` est la taille d'un fichier, `max-file` le nombre gardé.

## ✂️ 2. Les premières lignes ont disparu

```bash
docker logs essai-borne | head -n 3
docker logs essai-borne | tail -n 2
```

```text
3904
3905
3906
3999
4000
```

Le journal ne commence plus à 1, mais finit bien à 4000.

## 📂 3. Voir les fichiers

```bash
sudo ls -l /var/lib/docker/containers/$(docker ps -aq --no-trunc --filter name=essai-borne)
```

```text
-rw-r----- 1 root root 2250 Dec  9 04:42 60a06aa7dbf9...-json.log
-rw-r----- 1 root root 5015 Dec  9 04:42 60a06aa7dbf9...-json.log.1
```

`$( )` insère l'identifiant complet du conteneur. Deux fichiers `-json.log`.

## 🔤 4. Une faute de frappe est refusée

```bash
docker run --rm --log-opt max-siz=5k alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a true
```

```text
docker: Error response from daemon: unknown log opt 'max-siz' for json-file log driver

Run 'docker run --help' for more information
```

## ♻️ 5. Changer la limite impose de recréer

```bash
docker update --log-opt max-size=1k essai-borne
```

```text
unknown flag: --log-opt

Usage:  docker update [OPTIONS] CONTAINER [CONTAINER...]

Run 'docker update --help' for more information
```

Les réglages de journal sont fixés à la création. Supprimez le conteneur et relancez-le avec les nouvelles options et les mêmes autres réglages (labels compris).

## 🧹 Nettoyage

```bash
docker rm -f essai-borne
```

Le conteneur d'essai a disparu.

## 🎯 Le challenge

À vous : un service dont le journal peut devenir trop gros.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-rotation-des-journaux
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-rotation-des-journaux
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-rotation-des-journaux
```
