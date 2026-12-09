# Go back to the previous version, when possible

Putting the old image back is easy. But if the new one **changed the shape of the data**, the old one can no longer read it.

Related page: [Update, and roll back without losing data](https://www.stephane-robert.info/en/docs/docker/update-and-roll-back-without-losing-data/).

## 🔧 Before you start

```bash
dsoxlab run compose-retour-arriere
```

The lab prepares its images and the `/opt/lab-retour` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Version 1 and its data

```bash
mkdir essai-retour
cd essai-retour
```

Everything happens in a practice folder.

`RELEASE` simulates the version number. In real life the `image` line changes, with its digest.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "1"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app sh -c 'echo format-1 > /data/format.txt; echo premiere-note > /data/notes.txt'
```

## ⬆️ 2. Update

Version 2, compatible: the format does not change.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "2"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app sh -c 'echo note-de-la-v2 >> /data/notes.txt'
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
 Container essai-retour-app-1 Recreate
 Container essai-retour-app-1 Recreated
format-1
premiere-note
note-de-la-v2
```

The notes are kept.

## ⬇️ 3. Roll back

Put the old value back in the file.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "1"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
 Container essai-retour-app-1 Recreate
 Container essai-retour-app-1 Recreated
format-1
premiere-note
note-de-la-v2
```

Rollback succeeded with no loss: the volume stayed and the format is the same.

## 💾 4. Back up before a migration

```bash
docker compose cp app:/data ./sauvegarde
ls sauvegarde
```

```text
 essai-retour-app-1 Copying essai-retour-app-1:/data to ./sauvegarde
 essai-retour-app-1 Copied essai-retour-app-1:/data to ./sauvegarde
format.txt
notes.txt
```

`cp` copies the data out of the container. It is the only way back after a migration.

## 🧨 5. A migration

```bash
docker compose exec app sh -c 'echo format-2 > /data/format.txt'
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
format-2
premiere-note
note-de-la-v2
```

The format is now 2. Putting version 1 back would start the container, but it could no longer read its data. Always read the application answer, not just the `Up` state.

## 🧹 Clean up

```bash
docker compose down -v
cd
rm -r essai-retour
```

The practice stack, volume and folder are gone.

## 🎯 The challenge

Your turn: tell from which point there is no way back.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-retour-arriere
```

Connect again to work:

```bash
dsoxlab run compose-retour-arriere
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-retour-arriere
```
