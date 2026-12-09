# Keep a cache from one build to the next

A **cache mount** is a folder that survives between builds and never enters the image. Put there what you do not want to download again.

Related page: [Dockerfile best practices (in French)](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/).

## 🔧 Before you start

```bash
dsoxlab run buildkit-cache-monte
```

The lab prepares a project in `/opt/lab-buildkit-cache`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗄️ 1. Declare a cache

```bash
mkdir essai-montage
cd essai-montage
```

Everything happens in a practice folder.

`target` is the folder the command sees, `id` the cache name. The mount only applies to this `RUN`. The command adds a line to a log, then prints it.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
ARG VERSION
RUN --mount=type=cache,id=essai-paquets,target=/reserve \
    echo $VERSION >> /reserve/journal.txt && cat /reserve/journal.txt
```

## 🥇 2. First build

```bash
docker build --progress=plain --build-arg VERSION=un -t essai-montage:1 .
```

```text
#5 0.191 un
```

`--build-arg` gives `ARG VERSION` its value.

## 🥈 3. Second build: the cache is still there

```bash
docker build --progress=plain --build-arg VERSION=deux -t essai-montage:2 .
```

```text
#5 0.167 un
#5 0.167 deux
```

The value changed, so the `RUN` runs again. It finds the line from the first build.

## 🕳️ 4. The image does not contain it

```bash
docker run --rm essai-montage:2 ls /reserve
```

```text
ls: /reserve: No such file or directory
```

The folder does not even exist: what is in a cache stays out of the image.

## 🤝 5. Find it from another Dockerfile

Same `id`, other path.

```bash
nano Dockerfile.autre
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN --mount=type=cache,id=essai-paquets,target=/ailleurs cat /ailleurs/journal.txt
```

```bash
docker build --progress=plain --no-cache-filter=stage-0 -f Dockerfile.autre -t essai-montage:3 .
```

```text
#5 0.169 un
#5 0.169 deux
```

It is the same content. `--no-cache-filter` forces this stage to run again without touching the mount.

## ⚠️ 6. A cache is not a backup

```bash
docker buildx du --filter type=exec.cachemount
```

```text
ID                           RECLAIMABLE   SIZE      LAST ACCESSED
pdc7q1ca7pedikf1r3sl47dbl*   true          8.192kB   Less than a second ago
```

This is the space used by cache mounts. A Docker cleanup can empty them at any time: a build must succeed with an empty cache.

## 🧹 Clean up

```bash
cd
rm -r essai-montage
docker rmi essai-montage:1 essai-montage:2 essai-montage:3
```

The practice images and folder are gone. The small `essai-paquets` cache stays in Docker and does no harm.

## 🎯 The challenge

Your turn: the dependency must no longer be reinstalled at each source change.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge buildkit-cache-monte
```

Connect again to work:

```bash
dsoxlab run buildkit-cache-monte
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check buildkit-cache-monte
```
