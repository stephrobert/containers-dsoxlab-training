# A tag moves, a digest does not

Publishing twice under the same tag replaces what the tag names. The **digest** always names the same content.

Related page: [Publish and pull an image in a controlled way](https://www.stephane-robert.info/en/docs/docker/publish-and-pull-an-image/).

## 🔧 Before you start

```bash
dsoxlab run registry-tag-contre-digest
```

The lab prepares its files in `/opt/lab-registry-digest`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗄️ 1. Start a practice registry

```bash
mkdir essai-digest
cd essai-digest
```

Everything happens in a practice folder.

```bash
docker run -d --name essai-depot-digest -p 127.0.0.1:5098:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

A **registry** is the server where images are published. This one only listens on your machine.

## 🅰️ 2. Publish version A

```bash
echo 'version A' > version.txt
```

The image prints its version.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY version.txt /version.txt
CMD cat /version.txt
```

```bash
docker build -q -t 127.0.0.1:5098/essai/carnet:prod .
docker push 127.0.0.1:5098/essai/carnet:prod
```

```text
sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
The push refers to repository [127.0.0.1:5098/essai/carnet]
2dc7b1b94073: Pushed
4e1d021f0b6e: Pushed
44136fa355b3: Pushed
7b229517ed22: Pushed
prod: digest: sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d size: 855
```

**Write down the digest** on the last line.

## 🅱️ 3. Publish version B under the same tag

```bash
echo 'version B' > version.txt
docker build -q -t 127.0.0.1:5098/essai/carnet:prod .
docker push -q 127.0.0.1:5098/essai/carnet:prod
docker run --rm 127.0.0.1:5098/essai/carnet:prod
```

```text
sha256:05005ae9f461f18d1e1ab39a0b6202928e05eef801a37bae9aa1f91c135caa4e
127.0.0.1:5098/essai/carnet:prod
version B
```

The `prod` tag now gives B.

## 📌 4. Get A back by its digest

```bash
docker run --rm 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
```

```text
Unable to find image '127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d' locally
127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d: Pulling from essai/carnet
2dc7b1b94073: Pulling fs layer
7b229517ed22: Pulling fs layer
2dc7b1b94073: Already exists
7b229517ed22: Already exists
4e1d021f0b6e: Download complete
44136fa355b3: Already exists
2dc7b1b94073: Pull complete
Digest: sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
Status: Downloaded newer image for 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
version A
```

The digest comes after `@`. A is still there.

## 🏃 5. Run a container by digest

```bash
docker run -d --name essai-par-tag 127.0.0.1:5098/essai/carnet:prod sleep 600
docker run -d --name essai-par-digest 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d sleep 600
docker ps --filter name=essai-par
```

```text
34f4db5cf259...
f7171e7ae894...
CONTAINER ID   IMAGE                              COMMAND       CREATED                  STATUS                  PORTS     NAMES
f7171e7ae894   127.0.0.1:5098/essai/carnet        "sleep 600"   Less than a second ago   Up Less than a second             essai-par-digest
34f4db5cf259   127.0.0.1:5098/essai/carnet:prod   "sleep 600"   Less than a second ago   Up Less than a second             essai-par-tag
```

The `IMAGE` column shows the reference used at start. Recreated tomorrow, the container started by tag may get other content. The other one will not.

## 🧹 Clean up

```bash
docker rm -f essai-par-tag essai-par-digest essai-depot-digest
docker rmi -f $(docker images -q 127.0.0.1:5098/essai/carnet)
cd
rm -r essai-digest
```

The practice containers, registry, images and folder are gone.

## 🎯 The challenge

Your turn: the `stable` tag moved, get back to the first delivery.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge registry-tag-contre-digest
```

Connect again to work:

```bash
dsoxlab run registry-tag-contre-digest
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check registry-tag-contre-digest
```
