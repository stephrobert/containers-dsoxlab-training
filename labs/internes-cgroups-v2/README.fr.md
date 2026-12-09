# Limiter la mémoire et les processus

Sans réglage, un conteneur peut prendre toute la mémoire. Vous allez poser des limites et les relire là où le noyau les range.

Page associée : [Namespaces et cgroups : mesurer l'isolation d'un conteneur](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/sous-le-capot/).

## 🔧 Avant de commencer

```bash
dsoxlab run internes-cgroups-v2
```

Le lab prépare les conteneurs `mesure` et `libre`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📊 1. Voir la consommation

```bash
docker run -d --name essai-large alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker stats --no-stream essai-large
```

```text
e70dcf54aae3...
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O        BLOCK I/O   PIDS
e70dcf54aae3   essai-large   0.00%     336KiB / 9.712GiB   0.00%     1.25kB / 84B   0B / 0B     1
```

La colonne `MEM USAGE / LIMIT` compare la mémoire utilisée à la limite. Sans réglage, la limite est toute la mémoire de la machine.

## 🧢 2. Poser une limite

```bash
docker run -d --name essai-borne --memory 64m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker stats --no-stream essai-borne
```

```text
fbb44c51d515...
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O      BLOCK I/O   PIDS
fbb44c51d515   essai-borne   0.00%     352KiB / 64MiB      0.54%     348B / 84B   0B / 0B     1
```

`--memory 64m` plafonne à 64 Mio.

## 📂 3. Lire la limite côté noyau

```bash
docker exec essai-borne cat /sys/fs/cgroup/memory.max
```

```text
67108864
```

Un **cgroup** est le groupe où le noyau compte et limite les ressources. La valeur est en octets : 64 × 1024 × 1024.

```bash
docker exec essai-large cat /sys/fs/cgroup/memory.max
```

```text
max
```

`max` : aucune limite.

## 🗺️ 4. Le même fichier vu de la machine

```bash
ls -d /sys/fs/cgroup/system.slice/docker-*.scope
```

```text
/sys/fs/cgroup/system.slice/docker-e70dcf54aae3....scope
/sys/fs/cgroup/system.slice/docker-fbb44c51d515....scope
```

Chaque conteneur a son dossier. Le long nom est l'identifiant **complet** du conteneur, que `docker ps --no-trunc` affiche.

```bash
docker ps --no-trunc --filter name=essai-borne
```

```text
CONTAINER ID                                                       IMAGE                                                                                   COMMAND        CREATED         STATUS         PORTS     NAMES
fbb44c51d515...   alpine:3.24.3@sha256:be2656061b53...   "sleep 3600"   2 seconds ago   Up 2 seconds             essai-borne
```

## 🔢 5. Limiter les processus

```bash
docker run -d --name essai-peu --pids-limit 20 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-peu cat /sys/fs/cgroup/pids.max
```

```text
4948d2b63b3d...
20
```

`--pids-limit` protège la machine d'un programme qui crée des processus sans fin.

## 💥 6. Dépasser la limite

```bash
docker run --name essai-glouton --memory 32m --memory-swap 32m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a tail /dev/zero
docker ps -a --filter name=essai-glouton
```

```text
CONTAINER ID   IMAGE           COMMAND            CREATED        STATUS                                PORTS     NAMES
bca8c0462e42   alpine:3.24.3   "tail /dev/zero"   1 second ago   Exited (137) Less than a second ago             essai-glouton
```

`tail /dev/zero` remplit la mémoire sans fin. Le noyau le tue : code `137`. `--memory-swap` égal à `--memory` interdit de déborder sur le disque.

```bash
docker inspect essai-glouton
```

```text
            "OOMKilled": true,
```

La ligne `OOMKilled` confirme que c'est la mémoire qui a manqué.

## 🧹 Nettoyage

```bash
docker rm -f essai-large essai-borne essai-peu essai-glouton
```

Les conteneurs d'essai ont disparu.

## 🎯 Le challenge

À vous : retrouver les limites de deux conteneurs et en brider un troisième.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge internes-cgroups-v2
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run internes-cgroups-v2
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check internes-cgroups-v2
```
