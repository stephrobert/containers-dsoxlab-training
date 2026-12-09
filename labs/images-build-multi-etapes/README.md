# Build in two stages

Build tools do not belong in the shipped image. A first stage builds, the second keeps the result only.

Related page: [Separate build from runtime: the multi-stage build](https://www.stephane-robert.info/en/docs/docker/build-in-multiple-stages/).

## 🔧 Before you start

```bash
dsoxlab run images-build-multi-etapes
```

The lab prepares a project in `/opt/lab-multietapes/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📁 1. A single stage

```bash
mkdir essai-etapes
cd essai-etapes
```

Everything happens in a practice folder.

```bash
echo 'bonjour' > source.txt
```

The `/outil` file imitates a 30 MB compiler. `tr` makes the product.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN dd if=/dev/urandom of=/outil bs=1M count=30
COPY source.txt /
RUN tr a-z A-Z < /source.txt > /produit.txt
```

```bash
docker build -q -t essai-etapes:1 .
docker run --rm essai-etapes:1 cat /produit.txt
docker images essai-etapes
```

```text
sha256:552686d964ea...
BONJOUR
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-etapes:1   552686d964ea       75.9MB         35.3MB
```

## ✌️ 2. Two stages

`AS fabrique` names the first stage. `COPY --from` takes the product only.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a AS fabrique
RUN dd if=/dev/urandom of=/outil bs=1M count=30
COPY source.txt /
RUN tr a-z A-Z < /source.txt > /produit.txt

FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --from=fabrique /produit.txt /produit.txt
```

```bash
docker build -q -t essai-etapes:2 .
docker run --rm essai-etapes:2 cat /produit.txt
docker images essai-etapes
```

```text
sha256:6a3d06dc4bbd...
BONJOUR
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-etapes:1   552686d964ea       75.9MB         35.3MB
essai-etapes:2   6a3d06dc4bbd       12.9MB         3.86MB
```

Same product, 30 MB less.

## 🔍 3. Check the tool is gone

```bash
docker run --rm essai-etapes:2 ls /outil
```

```text
ls: /outil: No such file or directory
```

## 🛠️ 4. Build one stage only

```bash
docker build -q --target fabrique -t essai-etapes:atelier .
docker run --rm essai-etapes:atelier ls -lh /outil
```

```text
sha256:ba6ab2999a62...
-rw-r--r--    1 root     root       30.0M Dec  8 23:09 /outil
```

`--target` stops at the named stage: handy to debug a build.

## 🧹 Clean up

```bash
cd
rm -r essai-etapes
docker rmi essai-etapes:1 essai-etapes:2 essai-etapes:atelier
```

The practice images and folder are gone.

## 🎯 The challenge

Your turn: remove tooling that no cleanup removes.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-build-multi-etapes
```

Connect again to work:

```bash
dsoxlab run images-build-multi-etapes
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-build-multi-etapes
```
