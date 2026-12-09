# Know which image really runs

A tag is a label that can move. The image identifier names one exact content.

Related page: [Read an OCI image and its identity](https://www.stephane-robert.info/en/docs/docker/read-an-oci-image-and-its-identity/).

## 🔧 Before you start

```bash
dsoxlab run images-identifier-image
```

The lab prepares the `inventaire:1.0` image. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🏗️ 1. Build a practice image

```bash
mkdir essai-identite
cd essai-identite
```

Everything happens in a practice folder.

`FROM` picks the starting image, `RUN` runs a command during the build.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN echo premiere > /version.txt
```

```bash
docker build -q -t essai-appli:1.0 .
```

```text
sha256:954f61e7a15d...
```

`-t` gives the name and tag, `.` says the files are in the current folder. The output is the image identifier.

## 🏷️ 2. Rebuild under the same tag

```bash
docker run -d --name essai-ancien essai-appli:1.0 sleep 600
sed -i 's/premiere/seconde/' Dockerfile
docker build -q -t essai-appli:1.0 .
```

```text
910c4f9f1459...
sha256:19d9226d34ae...
```

`sed -i` replaces a word in the file. Same tag, different identifier.

## 🕰️ 3. The container keeps the old one

```bash
docker exec essai-ancien cat /version.txt
docker run --rm essai-appli:1.0 cat /version.txt
```

```text
premiere
seconde
```

Same tag, two contents. A container stays on the image it was created with.

```bash
docker ps --filter name=essai-ancien
```

```text
CONTAINER ID   IMAGE          COMMAND       CREATED         STATUS        PORTS     NAMES
910c4f9f1459   954f61e7a15d   "sleep 600"   2 seconds ago   Up 1 second             essai-ancien
```

The `IMAGE` column no longer shows the tag but an identifier: the tag now names something else.

## 🪪 4. Read the exact identifier

```bash
docker images essai-appli
docker image inspect essai-appli:1.0
```

```text
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
essai-appli:1.0   19d9226d34ae       12.9MB         3.86MB
        "Id": "sha256:19d9226d34ae...",
            "essai-appli:1.0"
            "essai-appli@sha256:19d9226d34ae..."
```

The `Id` line gives the full identifier, starting with `sha256:`. This is a **digest**: a fingerprint computed from the content.

## 🌍 5. The digest of a published image

```bash
docker images --digests alpine
```

```text
REPOSITORY   TAG       DIGEST                                                                    IMAGE ID       CREATED       SIZE
alpine       <none>    sha256:f59abe656b69...   f59abe656b69   4 weeks ago   13MB
alpine       <none>    sha256:be2656061b53...   be2656061b53   6 weeks ago   13MB
```

A downloaded image also has the registry digest. `image@sha256:...` always names the same content.

## 🧹 Clean up

```bash
docker rm -f essai-ancien
cd
rm -r essai-identite
docker rmi essai-appli:1.0
```

The practice container, image and folder are gone.

## 🎯 The challenge

Your turn: the tag did not move, the content did.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-identifier-image
```

Connect again to work:

```bash
dsoxlab run images-identifier-image
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-identifier-image
```
