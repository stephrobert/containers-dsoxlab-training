# ENTRYPOINT and CMD: what do your arguments replace?

Two lines of a `Dockerfile` decide what a container runs. You will build two small
images and see the difference.

Related page (French): [Run a container and choose what it executes](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/).

## 🔧 Before you start

```bash
dsoxlab run container-entrypoint-et-cmd
```

You are connected to `docker.lab`. During the course, leave `img-cmd` and `img-entrypoint` alone: that is for the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## 📁 Prepare a folder

```bash
mkdir ~/essai-commande
cd ~/essai-commande
```

## 🧾 1. An image with `CMD`

A `Dockerfile` is the recipe of an image. `CMD` says what to run by default.

```bash
nano Dockerfile
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
FROM alpine:3.24
CMD ["echo", "bonjour"]
```

Build the image: `-t` names it, the dot means the current folder.

```bash
docker build -t essai-cmd .
docker run --rm essai-cmd
```

```text
bonjour
```

`--rm` removes the container as soon as it ends. Now add a word after the image name:

```bash
docker run --rm essai-cmd date
```

```text
Tue Dec  8 20:04:45 UTC 2026
```

`date` **replaced** the whole `CMD`. What you write there is a command:

```bash
docker run --rm essai-cmd salut
```

```text
... exec: "salut": executable file not found in $PATH
```

## 🚪 2. An image with `ENTRYPOINT`

Replace the content of the `Dockerfile`:

```bash
nano Dockerfile
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
FROM alpine:3.24
ENTRYPOINT ["echo", "message :"]
CMD ["bonjour"]
```

```bash
docker build -t essai-entree .
docker run --rm essai-entree
```

```text
message : bonjour
```

```bash
docker run --rm essai-entree salut
```

```text
message : salut
```

The `ENTRYPOINT` stays. Your word replaces only the `CMD` and becomes its argument.

## 🔓 3. Replace the `ENTRYPOINT`

You need `--entrypoint`, placed **before** the image name:

```bash
docker run --rm --entrypoint date essai-entree
```

```text
Tue Dec  8 20:04:47 UTC 2026
```

## 🔎 4. Read what an image declares

```bash
docker image inspect essai-entree --format '{{.Config.Entrypoint}} {{.Config.Cmd}}'
```

```text
[echo message :] [bonjour]
```

## 🧹 Cleanup

```bash
docker rmi essai-cmd essai-entree
cd ~
rm -r ~/essai-commande
```

## 🎯 The challenge

Your turn: produce four containers, each showing one rule.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-entrypoint-et-cmd
```

Connect again to work:

```bash
dsoxlab run container-entrypoint-et-cmd
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-entrypoint-et-cmd
```
