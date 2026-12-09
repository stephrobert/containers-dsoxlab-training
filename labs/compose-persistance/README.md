# Keep data when the stack is recreated

A recreated container starts again from its image: what it wrote is lost. A **volume** is a separate space that survives.

Related page: [Persist the data of a recreated stack](https://www.stephane-robert.info/en/docs/docker/persist-the-data-of-a-recreated-stack/).

## 🔧 Before you start

```bash
dsoxlab run compose-persistance
```

The lab prepares its images and the `/opt/lab-compose-persist` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📦 1. Declare a volume

```bash
mkdir essai-donnees
cd essai-donnees
```

Everything happens in a practice folder.

Under the service `volumes:`, `carnet:/data` mounts the `carnet` volume on `/data`. The volume is also declared at the bottom. `user` runs the process without root.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    user: "30100:30100"
    command: sleep 600
    volumes:
      - carnet:/data
volumes:
  carnet:
```

```bash
docker compose up -d
```

## 🔒 2. The volume belongs to root

```bash
docker compose exec app touch /data/note.txt
```

```text
touch: /data/note.txt: Permission denied
```

A new volume belongs to root, so user 30100 cannot write.

## 🔑 3. Prepare it once

```bash
docker compose run --rm --user 0 app chown 30100:30100 /data
docker compose run --rm --user 0 app chmod 700 /data
```

`run --rm` starts a throwaway container with the same volume. `--user 0`: as root, this once. `700` keeps the folder for its owner.

```bash
docker compose exec app ls -ld /data
```

```text
drwx------    2 30100    30100         4096 Dec  9 04:32 /data
```

## ♻️ 4. Write, destroy, find again

```bash
docker compose exec app sh -c 'echo important > /data/note.txt'
docker compose down
docker compose up -d
docker compose exec app cat /data/note.txt
```

```text
important
```

`down` removed the container, not the volume.

## 💣 5. The option that wipes everything

```bash
docker volume ls --filter name=essai
```

```text
DRIVER    VOLUME NAME
local     essai-donnees_carnet
```

`docker compose down -v` would delete this volume and its data. The cleanup below does it on purpose.

## 🧹 Clean up

```bash
docker compose down -v
cd
rm -r essai-donnees
```

The practice stack, volume and folder are gone.

## 🎯 The challenge

Your turn: data that must survive, readable by a single user.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-persistance
```

Connect again to work:

```bash
dsoxlab run compose-persistance
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-persistance
```
