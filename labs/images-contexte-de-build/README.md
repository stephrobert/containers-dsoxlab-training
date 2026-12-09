# What Docker sees during a build

The **context** is the folder sent to Docker. What is not in it does not exist for Docker, and what is in it may end up in the image.

Related page: [Write a Dockerfile (in French)](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/ecrire-dockerfile/).

## 🔧 Before you start

```bash
dsoxlab run images-contexte-de-build
```

The lab prepares a repository in `/opt/lab-contexte/depot`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📁 1. A file outside the folder

```bash
mkdir essai-contexte
cd essai-contexte
```

Everything happens in a practice folder.

```bash
mkdir appli commun
echo '2.1' > commun/version.txt
```

The image needs a file stored next to the `appli` folder.

```bash
nano appli/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY commun/version.txt /version.txt
```

```bash
docker build -q -t essai-contexte:1 appli
```

```text
Dockerfile:2
--------------------
   1 |     FROM alpine:3.24.3@sha256:be2656061b53...
   2 | >>> COPY commun/version.txt /version.txt
   3 |
--------------------
ERROR: failed to build: failed to solve: failed to compute cache key: failed to calculate checksum of ref s2ctws82spvpobxp09n21r5rt::i2bh3d6uz8t9hcn9kyvedgggb: "/commun/version.txt": not found
```

The context is `appli`: Docker does not see `commun`, even though the file exists.

## 🔭 2. Widen the context

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:1 .
docker run --rm essai-contexte:1 cat /version.txt
```

```text
sha256:2e5bdff17a60...
2.1
```

`-f` names the Dockerfile, the last argument the context: here the whole current folder.

## 🕳️ 3. What leaves without you wanting it

```bash
mkdir secrets
echo 'mot-de-passe' > secrets/jeton
```

`COPY .` takes the whole context.

```bash
nano appli/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY . /tout
```

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:2 .
docker run --rm essai-contexte:2 find /tout -type f
```

```text
sha256:adc101cf2522...
/tout/commun/version.txt
/tout/secrets/jeton
/tout/appli/Dockerfile
```

The token is in the image: anyone who gets it can read it.

## 🙈 4. Exclude with .dockerignore

This file, at the root of the context, lists what Docker must not receive.

```bash
nano .dockerignore
```

```text
secrets
```

```bash
docker build -q -f appli/Dockerfile -t essai-contexte:2 .
docker run --rm essai-contexte:2 find /tout -type f
```

```text
sha256:6ea7d88af9e6...
/tout/commun/version.txt
/tout/.dockerignore
/tout/appli/Dockerfile
```

`secrets` is no longer sent.

## 🧹 Clean up

```bash
cd
rm -r essai-contexte
docker rmi essai-contexte:1 essai-contexte:2
```

The practice images and folder are gone.

## 🎯 The challenge

Your turn: a build fails on a file that exists.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-contexte-de-build
```

Connect again to work:

```bash
dsoxlab run images-contexte-de-build
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-contexte-de-build
```
