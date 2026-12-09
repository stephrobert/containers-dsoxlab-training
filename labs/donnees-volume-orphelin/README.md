# Recover a volume without cleaning everything

An **orphan volume** is attached to no container, yet its data still exists. Spot it by its labels, and delete only what is certain.

Related page: [Recover orphan data without wiping everything](https://www.stephane-robert.info/en/docs/docker/recover-orphan-data/).

## 🔧 Before you start

```bash
dsoxlab run donnees-volume-orphelin
```

The lab prepares a service in `/opt/dsoxlab-donnees-volume-orphelin`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧰 1. Two volumes with labels

```bash
docker volume create --label equipe=essai essai-utile
docker volume create --label equipe=essai essai-vide
docker run --rm -v essai-utile:/d alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo recu-important > /d/recu.txt'
```

```text
essai-utile
essai-vide
```

`--label` sticks a `name=value` label on the volume.

## 🔎 2. Spot orphans

```bash
docker volume ls --filter dangling=true --filter label=equipe=essai
```

```text
DRIVER    VOLUME NAME
local     essai-utile
local     essai-vide
```

`dangling`: no container uses it. `--filter label=` keeps only volumes labeled `equipe=essai`.

## 📋 3. Check before acting

```bash
docker volume inspect essai-vide
```

```text
            "equipe": "essai"
        "Mountpoint": "/var/lib/docker/volumes/essai-vide/_data",
        "Name": "essai-vide",
```

Read `Labels`: this is the proof this is the volume you think it is.

## 👀 4. Read without changing

```bash
docker run --rm -v essai-utile:/data:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /data/recu.txt
```

```text
recu-important
```

`:ro`: read, do not touch.

## 🗑️ 5. Delete a single volume, by name

```bash
docker volume rm essai-vide
docker volume ls --filter label=equipe=essai
```

```text
essai-vide
DRIVER    VOLUME NAME
local     essai-utile
```

`docker volume prune` would delete **every** orphan volume, other teams' included. Always name the volume to remove.

## 🧹 Clean up

```bash
docker volume rm essai-utile
```

The practice volumes are gone.

## 🎯 The challenge

Your turn: attach an orphan volume to its service, and delete the other one, nothing else.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge donnees-volume-orphelin
```

Connect again to work:

```bash
dsoxlab run donnees-volume-orphelin
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check donnees-volume-orphelin
```
