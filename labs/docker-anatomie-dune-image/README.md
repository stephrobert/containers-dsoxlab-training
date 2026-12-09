# Anatomy of an image: layers and configuration

An image is a stack of file layers plus a configuration. You will build one and open it.

Related page (French): [Images, containers and registries](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/anatomie/).

## 🔧 Before you start

```bash
dsoxlab run docker-anatomie-dune-image
```

You are connected to `docker.lab`. During the course, leave `greffe:1.0` and `greffe:2.0` alone: that is for the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## 🏗️ 1. Build an image

```bash
mkdir ~/essai-couches
cd ~/essai-couches
```

```bash
nano Dockerfile
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
FROM alpine:3.24
RUN echo un > /un.txt
ENV COULEUR=bleu
LABEL auteur=moi
```

```bash
docker build -t essai-image:1 .
```

## 📚 2. See the image history

```bash
docker history essai-image:1
```

```text
IMAGE          CREATED        CREATED BY                                      SIZE
b6e09c5663d9   1 second ago   LABEL auteur=moi                                0B
<missing>      1 second ago   ENV COULEUR=bleu                                0B
<missing>      1 second ago   RUN /bin/sh -c echo un > /un.txt # buildkit     8.19kB
<missing>      4 weeks ago    CMD ["/bin/sh"]                                 0B
<missing>      4 weeks ago    ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…   9.09MB
```

Read from bottom to top. `ENV`, `LABEL` and `CMD` weigh `0B`: they change no file. Only
`ADD` and `RUN` add a file **layer** here.

## 🔢 3. Count the layers

```bash
docker image inspect essai-image:1 --format '{{len .RootFS.Layers}}'
```

```text
2
```

`len` counts items. Without it you get the list, one digest per layer:

```bash
docker image inspect essai-image:1 --format '{{.RootFS.Layers}}'
```

```text
[sha256:75f1d9657d88... sha256:ed413fbed168...]
```

## ⚙️ 4. Read the configuration

```bash
docker image inspect essai-image:1 --format '{{.Config.Env}}'
```

```text
[PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin COULEUR=bleu]
```

```bash
docker image inspect essai-image:1 --format '{{.Config.Labels}}'
```

```text
map[auteur:moi]
```

## ♻️ 5. Shared layers

Change the `Dockerfile`, keeping the first two lines:

```bash
nano Dockerfile
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
FROM alpine:3.24
RUN echo un > /un.txt
RUN echo deux > /deux.txt
```

```bash
docker build -t essai-image:2 .
docker image inspect essai-image:2 --format '{{.RootFS.Layers}}'
```

```text
[sha256:75f1d9657d88... sha256:ed413fbed168... sha256:4f42b35f3596...]
```

The first two digests are **the same**: those layers are stored only once. Adding image
sizes therefore counts the same thing twice.

## 🧹 Cleanup

```bash
docker rmi essai-image:1 essai-image:2
cd ~
rm -r ~/essai-couches
```

## 🎯 The challenge

Your turn: count the layers of two images and find a value in their configuration.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-anatomie-dune-image
```

Connect again to work:

```bash
dsoxlab run docker-anatomie-dune-image
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-anatomie-dune-image
```
