# Publish an image and get it back

An image built here only exists on your machine. To share it you **publish** it to a registry.

Related page: [Publish and pull an image in a controlled way](https://www.stephane-robert.info/en/docs/docker/publish-and-pull-an-image/).

## 🔧 Before you start

```bash
dsoxlab run registry-tag-push-pull
```

The lab prepares its files in `/opt/lab-registry-push`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗄️ 1. Start a practice registry

```bash
mkdir essai-registre
cd essai-registre
```

Everything happens in a practice folder.

```bash
docker run -d --name essai-depot -p 127.0.0.1:5099:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

A **registry** is the server where images are published. This one only listens on your machine.

## 🏗️ 2. Build an image

```bash
echo 'note du jour' > note.txt
```

The image prints a note.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY note.txt /note.txt
CMD cat /note.txt
```

```bash
docker build -q -t essai-note:1.0 .
```

```text
sha256:b85b20ecb4c148690220ad6a09f040874450be113103b92523aae7fc191b9412
```

## 🏷️ 3. The name says where to publish

```bash
docker tag essai-note:1.0 127.0.0.1:5099/essai/note:1.0
docker images 127.0.0.1:5099/essai/note
```

```text
IMAGE                           ID             DISK USAGE   CONTENT SIZE   EXTRA
127.0.0.1:5099/essai/note:1.0   b85b20ecb4c1         13MB         3.86MB
```

`docker tag` adds a second name to the same image. The `127.0.0.1:5099` part names the registry.

## 📤 4. Publish

```bash
docker push 127.0.0.1:5099/essai/note:1.0
```

```text
The push refers to repository [127.0.0.1:5099/essai/note]
8e4b07c70542: Pushed
44136fa355b3: Pushed
63451310c9ae: Pushed
7b229517ed22: Pushed
1.0: digest: sha256:b85b20ecb4c148690220ad6a09f040874450be113103b92523aae7fc191b9412 size: 855
```

The last line gives the **digest**: the exact fingerprint of what was published.

## 🔎 5. Check on the registry side

```bash
curl -s http://127.0.0.1:5099/v2/_catalog
curl -s http://127.0.0.1:5099/v2/essai/note/tags/list
```

```text
{"repositories":["essai/note"]}
{"name":"essai/note","tags":["1.0"]}
```

The registry answers web requests. The first lists repositories, the second tags. This proves the image left your machine.

## 📦 6. Fetch without Docker

```bash
skopeo copy -q --src-tls-verify=false docker://127.0.0.1:5099/essai/note:1.0 docker-archive:note.tar:essai-copie:1.0
ls -l note.tar
```

```text
-rw-r--r-- 1 ansible ansible 8722432 Dec  9 04:27 note.tar
```

`skopeo` copies an image without the Docker daemon, so it cannot cheat with what your machine already has. `--src-tls-verify=false` accepts this unencrypted registry.

## ▶️ 7. Load and run

```bash
docker load -i note.tar
docker run --rm --network none essai-copie:1.0
```

```text
Loaded image: essai-copie:1.0
note du jour
```

`--network none` cuts the network: everything comes from the archive.

## 🧹 Clean up

```bash
docker rm -f essai-depot
docker rmi essai-note:1.0 127.0.0.1:5099/essai/note:1.0 essai-copie:1.0
cd
rm -r essai-registre
```

The practice registry, images and folder are gone.

## 🎯 The challenge

Your turn: an image only exists on your machine, publish it.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge registry-tag-push-pull
```

Connect again to work:

```bash
dsoxlab run registry-tag-push-pull
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check registry-tag-push-pull
```
