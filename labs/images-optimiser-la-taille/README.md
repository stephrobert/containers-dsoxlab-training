# Find where the megabytes go

Each instruction adds a layer, and a layer is never erased. Changing or deleting a file later does not free the space.

Related page: [Inspect and shrink a Docker image without breaking it](https://www.stephane-robert.info/en/docs/docker/inspect-and-shrink-an-image/).

## 🔧 Before you start

```bash
dsoxlab run images-optimiser-la-taille
```

The lab prepares a project in `/opt/lab-taille/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📁 1. An image that grows

```bash
mkdir essai-taille
cd essai-taille
```

Everything happens in a practice folder.

```bash
dd if=/dev/urandom of=donnees.bin bs=1M count=20
```

```text
20+0 records in
20+0 records out
20971520 bytes (21 MB, 20 MiB) copied, 0.0419295 s, 500 MB/s
```

Copy 20 MB, then only change the file permissions.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY donnees.bin /app/
RUN chmod 600 /app/donnees.bin
```

```bash
docker build -q -t essai-taille:1 .
docker history essai-taille:1
```

```text
sha256:f22c13642608...
IMAGE          CREATED        CREATED BY                                      SIZE      COMMENT
f22c13642608   1 second ago   RUN /bin/sh -c chmod 600 /app/donnees.bin # …   21MB      buildkit.dockerfile.v0
<missing>      1 second ago   COPY donnees.bin /app/ # buildkit               21MB      buildkit.dockerfile.v0
<missing>      6 weeks ago    CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago    ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

`COPY` weighs 20 MB, and so does `chmod`: changing a file copies it into the new layer.

## 🎯 2. Do the work at copy time

`--chmod` sets permissions during the copy.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --chmod=600 donnees.bin /app/
```

```bash
docker build -q -t essai-taille:2 .
docker images essai-taille
```

```text
sha256:79b4e03b950b...
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-taille:1   f22c13642608       96.9MB         45.8MB
essai-taille:2   79b4e03b950b       54.9MB         24.8MB
```

The second image is much smaller: the 21 MB `chmod` layer is gone.

## 🗑️ 3. Deleting later is useless

Copy then delete.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY donnees.bin /tmp/
RUN rm /tmp/donnees.bin
```

```bash
docker build -q -t essai-taille:3 .
docker run --rm essai-taille:3 ls /tmp
docker history essai-taille:3
```

```text
sha256:6a686dcdbf01...
IMAGE          CREATED        CREATED BY                                      SIZE      COMMENT
6a686dcdbf01   1 second ago   RUN /bin/sh -c rm /tmp/donnees.bin # buildkit   8.19kB    buildkit.dockerfile.v0
<missing>      1 second ago   COPY donnees.bin /tmp/ # buildkit               21MB      buildkit.dockerfile.v0
<missing>      6 weeks ago    CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago    ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

The file is gone from the container, but the `COPY` layer still weighs 20 MB.

## 📏 4. Compare

```bash
docker images essai-taille
```

```text
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-taille:1   f22c13642608       96.9MB         45.8MB
essai-taille:2   79b4e03b950b       54.9MB         24.8MB
essai-taille:3   6a686dcdbf01       54.9MB         24.8MB
```

Always measure before and after.

## 🧹 Clean up

```bash
cd
rm -r essai-taille
docker rmi essai-taille:1 essai-taille:2 essai-taille:3
```

The practice images and folder are gone.

## 🎯 The challenge

Your turn: an image carries its content several times.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-optimiser-la-taille
```

Connect again to work:

```bash
dsoxlab run images-optimiser-la-taille
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-optimiser-la-taille
```
