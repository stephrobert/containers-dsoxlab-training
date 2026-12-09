# Find which container fills the disk

An image is read-only. Each container adds its own layer on top, where it writes. You will weigh it and empty it.

Related page: [Docker volumes: keep your data and mount files](https://www.stephane-robert.info/en/docs/docker/keep-data-and-mount-files/).

## 🔧 Before you start

```bash
dsoxlab run internes-stockage-des-images
```

The lab prepares the `collecteur`, `indexeur` and `archiveur` containers. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## ⚖️ 1. Weigh the layers

```bash
docker run -d --name essai-sobre alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker run -d --name essai-bavard alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-bavard dd if=/dev/urandom of=/tmp/gros.bin bs=1M count=50
```

```text
d517dd734631...
dec0b2f6adec...
50+0 records in
50+0 records out
52428800 bytes (50.0MB) copied, 0.100655 seconds, 496.7MB/s
```

```bash
docker ps --size --filter name=essai-
```

```text
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                  PORTS     NAMES          SIZE
dec0b2f6adec   alpine:3.24.3   "sleep 3600"   Less than a second ago   Up Less than a second             essai-bavard   52.4MB (virtual 61.5MB)
d517dd734631   alpine:3.24.3   "sleep 3600"   1 second ago             Up Less than a second             essai-sobre    4.1kB (virtual 9.11MB)
```

The `SIZE` column first gives what the container wrote. In brackets, the virtual size adds the image size.

## 🔍 2. See what was written

```bash
docker diff essai-bavard
```

```text
C /tmp
A /tmp/gros.bin
```

`A` marks an added file, `C` a changed item.

```bash
docker exec essai-bavard du -h /tmp/gros.bin
```

```text
50.0M	/tmp/gros.bin
```

`du` gives the space really used on disk.

## 🎭 3. A size that lies

```bash
docker exec essai-sobre truncate -s 500M /tmp/creux.bin
docker exec essai-sobre ls -lh /tmp/creux.bin
docker exec essai-sobre du -h /tmp/creux.bin
```

```text
-rw-r--r--    1 root     root      500.0M Dec  8 23:05 /tmp/creux.bin
0	/tmp/creux.bin
```

`ls` says 500 MB, `du` says zero: this sparse file uses nothing. To find what fills a disk, trust `du`.

## 🧽 4. Free the space without recreating

```bash
docker exec essai-bavard rm /tmp/gros.bin
docker ps --size --filter name=essai-bavard
```

```text
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                  PORTS     NAMES          SIZE
dec0b2f6adec   alpine:3.24.3   "sleep 3600"   Less than a second ago   Up Less than a second             essai-bavard   8.19kB (virtual 9.11MB)
```

Deleting the file inside the container is enough. The container was not recreated.

## 🗄️ 5. The overall view

```bash
docker system df
```

```text
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          13        2         3.121GB   1.634GB (52%)
Containers      11        2         17.02MB   17.01MB (99%)
Local Volumes   10        9         9.08GB    0B (0%)
Build Cache     56        0         290.1MB   473.3kB
```

Images, containers, volumes and build cache: `RECLAIMABLE` shows what could be recovered.

## 🧹 Clean up

```bash
docker rm -f essai-sobre essai-bavard
```

The practice containers are gone, and their files with them.

## 🎯 The challenge

Your turn: one of the three containers is filling the disk.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge internes-stockage-des-images
```

Connect again to work:

```bash
dsoxlab run internes-stockage-des-images
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check internes-stockage-des-images
```
