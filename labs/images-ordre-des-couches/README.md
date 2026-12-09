# Order a Dockerfile to keep the cache

Docker reuses a step as long as nothing changed before it. The order of the lines decides the build time.

Related page: [Dockerfile best practices (in French)](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/).

## 🔧 Before you start

```bash
dsoxlab run images-ordre-des-couches
```

The lab prepares a project in `/opt/lab-couches/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📁 1. A small project

```bash
mkdir essai-couches
cd essai-couches
```

Everything happens in a practice folder.

```bash
date +%N > besoins.txt
date +%N > code.sh
```

`date +%N` writes a different number each time: it imitates an edit.

`COPY . /app` copies the whole folder. `sleep 5` imitates a long install.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY . /app
RUN sleep 5 && echo installation faite
```

## 🐌 2. See the problem

```bash
docker build --progress=plain -t essai-couches:1 .
```

```text
#5 [1/3] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/3] COPY . /app
#7 [3/3] RUN sleep 5 && echo installation faite
#7 5.171 installation faite
#7 DONE 5.2s
```

`--progress=plain` shows every step.

```bash
date +%N > code.sh
docker build --progress=plain -t essai-couches:1 .
```

```text
#5 [1/3] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/3] COPY . /app
#7 [3/3] RUN sleep 5 && echo installation faite
#7 5.153 installation faite
#7 DONE 5.2s
```

Only the code changed, yet the install runs again: it comes after the `COPY` of the whole folder.

## 🔀 3. Change the order

Copy first what rarely changes, install, then copy the code.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY besoins.txt /app/
RUN sleep 5 && echo installation faite
COPY code.sh /app/
```

```bash
docker build --progress=plain -t essai-couches:2 .
```

```text
#5 [1/4] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#5 CACHED
#6 [2/4] COPY besoins.txt /app/
#7 [3/4] RUN sleep 5 && echo installation faite
#7 5.145 installation faite
#7 DONE 5.2s
#8 [4/4] COPY code.sh /app/
```

## 🚀 4. The cache works

```bash
date +%N > code.sh
docker build --progress=plain -t essai-couches:2 .
```

```text
#5 [1/4] FROM docker.io/library/alpine:3.24.3@sha256:be2656061b53...
#6 [2/4] COPY besoins.txt /app/
#6 CACHED
#7 [3/4] RUN sleep 5 && echo installation faite
#7 CACHED
#8 [4/4] COPY code.sh /app/
```

`CACHED` in front of the install: it does not run again. Only the code copy does.

## 📚 5. See the layers

```bash
docker history essai-couches:2
```

```text
IMAGE          CREATED                  CREATED BY                                      SIZE      COMMENT
4bb12d3419c8   Less than a second ago   COPY code.sh /app/ # buildkit                   12.3kB    buildkit.dockerfile.v0
<missing>      1 second ago             RUN /bin/sh -c sleep 5 && echo installation …   4.1kB     buildkit.dockerfile.v0
<missing>      6 seconds ago            COPY besoins.txt /app/ # buildkit               12.3kB    buildkit.dockerfile.v0
<missing>      6 weeks ago              CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      6 weeks ago              ADD alpine-minirootfs-3.24.3-x86_64.tar.gz /…   9.08MB    buildkit.dockerfile.v0
```

Each line is a layer, newest on top.

## 🧹 Clean up

```bash
cd
rm -r essai-couches
docker rmi essai-couches:1 essai-couches:2
```

The practice images and folder are gone.

## 🎯 The challenge

Your turn: a build redoes everything at each change.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-ordre-des-couches
```

Connect again to work:

```bash
dsoxlab run images-ordre-des-couches
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-ordre-des-couches
```
