# Limiter la mémoire d'un conteneur

Quand un conteneur dépasse sa mémoire, le noyau tue le processus fautif : c'est l'**OOM kill** (*out of memory*). Cela protège le reste de la machine.

Page associée : [Plafonner la mémoire et le nombre de tâches](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/memoire-et-taches/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-memoire-et-oom
```

Le lab prépare un service dans `/opt/dsoxlab-container-memoire-et-oom`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Déclarer la mémoire et le swap

```bash
mkdir essai-memoire
cd essai-memoire
```

Tout se passe dans un dossier d'essai.

`mem_limit` plafonne la mémoire. `memswap_limit` plafonne mémoire **et** swap ; en l'égalant à `mem_limit`, on interdit tout swap.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    mem_limit: 32m
    memswap_limit: 32m
```

```bash
docker compose up -d
```

## 🔎 2. Lire ce que le noyau applique

```bash
docker compose exec worker cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.swap.max
```

```text
33554432
0
```

`33554432` octets, soit 32 Mio, et `0` pour le swap.

## 🍽️ 3. Dépasser la limite

```bash
docker compose exec worker tail /dev/zero
echo "code de sortie : $?"
```

```text
code de sortie : 137
```

`tail` essaie de lire un flux sans fin en mémoire. Le noyau l'arrête sans message ; le code `137` (128 + signal 9) le dit.

## 📋 4. Lire le compteur

```bash
docker compose exec worker cat /sys/fs/cgroup/memory.events
```

```text
low 0
high 0
max 20
oom 1
oom_kill 1
oom_group_kill 0
```

`oom_kill 1` : un processus a été tué. Les autres lignes comptent les moments où la limite a été touchée.

## 💚 5. Le service est resté

```bash
docker compose ps
```

```text
NAME                     IMAGE                                                                                   COMMAND       SERVICE   CREATED                  STATUS                  PORTS
essai-memoire-worker-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"   worker    Less than a second ago   Up Less than a second
```

Seul le processus lancé par `exec` est mort, pas le conteneur. Si c'était le processus principal, le conteneur s'arrêterait (code `137`).

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-memoire
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : ramener un service de 96 à 32 Mio, sans swap.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-memoire-et-oom
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-memoire-et-oom
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-memoire-et-oom
```
