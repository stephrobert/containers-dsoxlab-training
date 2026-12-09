# Limiter le nombre de processus d'un conteneur

Un programme qui se multiplie sans fin peut bloquer la machine. `pids_limit` plafonne le nombre de processus d'un conteneur.

Page associée : [Plafonner la mémoire et le nombre de tâches](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/memoire-et-taches/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-limite-de-processus
```

Le lab prépare un service dans `/opt/dsoxlab-container-limite-de-processus`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Déclarer la limite

```bash
mkdir essai-processus
cd essai-processus
```

Tout se passe dans un dossier d'essai.

`pids_limit: 16` : pas plus de 16 processus dans ce conteneur. `init: true` ajoute un petit processus 1 qui nettoie les processus terminés ; sans lui, ils restent comptés et la limite reste atteinte.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    init: true
    pids_limit: 16
```

```bash
docker compose up -d
```

## 🔎 2. Lire la limite côté noyau

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.max
```

```text
16
```

`pids.max` est la valeur réellement appliquée. Un `ulimit` dans un shell ne la change pas.

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.current /sys/fs/cgroup/pids.events
```

```text
3
max 0
```

`pids.current` est le nombre actuel. `max 0` dans `pids.events` : la limite n'a encore jamais refusé de processus.

## 💥 3. Provoquer une rafale

```bash
docker compose exec worker sh -c 'for i in $(seq 24); do sleep 2 & done; wait'
sleep 4
```

```text
sh: can't fork: Resource temporarily unavailable
```

24 processus d'un coup, la limite est de 16 : les derniers échouent (`can't fork`). Le `sleep 4` laisse finir les processus restants avant la mesure.

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.events
```

```text
max 1
```

`max` a augmenté : le noyau a refusé des processus. C'est la preuve que la limite agit.

## 💚 4. Le service a survécu

```bash
docker compose ps
```

```text
NAME                       IMAGE                                                                                   COMMAND       SERVICE   CREATED         STATUS         PORTS
essai-processus-worker-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"   worker    6 seconds ago   Up 6 seconds
```

Le conteneur tourne toujours : seuls les processus en trop ont été refusés.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-processus
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : ramener un service de 32 à 16 processus sans perdre ses autres limites.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-limite-de-processus
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-limite-de-processus
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-limite-de-processus
```
