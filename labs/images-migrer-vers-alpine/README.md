# Move to a smaller base image

Alpine is much smaller than Debian, but the tools are not the same. You will see what breaks.

Related page: [Choose a base image (in French)](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/choisir-une-image-de-base/).

## 🔧 Before you start

```bash
dsoxlab run images-migrer-vers-alpine
```

The lab prepares a project in `/opt/lab-migration/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## ⚖️ 1. Compare two bases

```bash
docker pull -q alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
docker pull -q debian:trixie-slim
docker images debian
docker images alpine
```

```text
docker.io/library/alpine:3.24.3@sha256:be2656061b53...
docker.io/library/debian:trixie-slim
IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
debian:trixie-slim   8aa5a7bf5a19        119MB         31.8MB
IMAGE                                                                            ID             DISK USAGE   CONTENT SIZE   EXTRA
alpine@sha256:be2656061b53...   be2656061b53         13MB         3.94MB
alpine@sha256:f59abe656b69...   f59abe656b69         13MB         3.94MB
```

Look at the size column.

## 📜 2. A script written for bash

```bash
mkdir essai-base
cd essai-base
```

Everything happens in a practice folder.

This script uses an array, a `bash` feature.

```bash
nano salut.sh
```

```bash
#!/bin/bash
noms=(Ana Ben)
echo "bonjour ${noms[0]}"
```

`CMD` gives the command run at start.

```bash
nano Dockerfile
```

```dockerfile
FROM debian:trixie-slim
COPY --chmod=755 salut.sh /salut.sh
CMD ["/salut.sh"]
```

```bash
docker build -q -t essai-base:debian .
docker run --rm essai-base:debian
```

```text
sha256:403f26dce21c...
bonjour Ana
```

## 💥 3. Change FROM only

```bash
sed -i 's|^FROM .*|FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a|' Dockerfile
docker build -q -t essai-base:alpine .
docker run --rm essai-base:alpine
```

```text
sha256:4111b5ba2993...
exec /salut.sh: no such file or directory
```

The message blames `/salut.sh`, which is there. What is missing in Alpine is `/bin/bash`, named on its first line.

## 🔧 4. Write for sh

Alpine ships `sh`. Avoid arrays.

```bash
nano salut.sh
```

```sh
#!/bin/sh
set -- Ana Ben
echo "bonjour $1"
```

```bash
docker build -q -t essai-base:alpine .
docker run --rm essai-base:alpine
```

```text
sha256:2741299b2449...
bonjour Ana
```

## 📏 5. Measure the gain

```bash
docker images essai-base
```

```text
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-base:alpine   2741299b2449         13MB         3.86MB
essai-base:debian   403f26dce21c        118MB         29.8MB
```

The same result, in a much smaller image.

## 🧹 Clean up

```bash
cd
rm -r essai-base
docker rmi essai-base:debian essai-base:alpine debian:trixie-slim
```

The practice images and folder are gone.

## 🎯 The challenge

Your turn: shrink an image without changing its result.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-migrer-vers-alpine
```

Connect again to work:

```bash
dsoxlab run images-migrer-vers-alpine
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-migrer-vers-alpine
```
