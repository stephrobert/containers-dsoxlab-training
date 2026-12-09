# Limiter le processeur d'un conteneur

Il y a deux façons de limiter le processeur : rationner le temps, ou réserver des cœurs. Elles ne se voient pas de la même manière.

Page associée : [Brider un conteneur : processeur, ulimits et mémoire partagée](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/brider-un-conteneur/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-limite-cpu
```

Le lab prépare le conteneur `brideur`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧮 1. Combien de cœurs ?

```bash
nproc
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a nproc
```

```text
4
4
```

`nproc` compte les processeurs utilisables. Sans limite, le conteneur voit tous ceux de la machine.

## ⏳ 2. Rationner le temps

```bash
docker run -d --name essai-quart --cpus 0.25 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-quart cat /sys/fs/cgroup/cpu.max
```

```text
b2741e55dfce...
25000 100000
```

Deux nombres : sur chaque période de 100 000 microsecondes, le conteneur en reçoit 25 000.

```bash
docker exec essai-quart nproc
```

```text
4
```

Il voit pourtant tous les cœurs : `--cpus` limite le temps, pas la vue.

## 🔥 3. Mettre sous charge

```bash
docker exec -d essai-quart sh -c 'while true; do :; done'
sleep 5
docker stats --no-stream essai-quart
```

```text
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O         BLOCK I/O   PIDS
b2741e55dfce   essai-quart   24.77%    532KiB / 9.712GiB   0.01%     2.01kB / 126B   0B / 0B     2
```

La boucle réclame un cœur entier. `CPU %` reste près de 25 %.

## 🚦 4. Compter les freinages

```bash
docker exec essai-quart cat /sys/fs/cgroup/cpu.stat
```

```text
nr_periods 66
nr_throttled 64
throttled_usec 5008751
nr_bursts 0
```

`nr_throttled` compte les périodes où le noyau a suspendu le conteneur. C'est la preuve que la limite agit.

## 📌 5. Réserver un cœur

```bash
docker run --rm --cpuset-cpus 0 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a nproc
```

```text
1
```

`--cpuset-cpus 0` n'autorise que le cœur numéro 0 : le conteneur n'en voit qu'un.

## 🧹 Nettoyage

```bash
docker rm -f essai-quart
```

Le conteneur d'essai a disparu.

## 🎯 Le challenge

À vous : un service bridé est lent, il faut comprendre ce qu'il voit.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-limite-cpu
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-limite-cpu
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-limite-cpu
```
