# Pin the base image of a Dockerfile

`FROM image:tag` takes what the tag names on build day. `FROM image@sha256:...` always takes the same content.

Related page: [Pin a base image, and deliver it offline](https://www.stephane-robert.info/en/docs/docker/pin-a-base-and-deliver-offline/).

## 🔧 Before you start

```bash
dsoxlab run images-epingler-par-digest
```

The lab prepares its files in `/opt/lab-image-pin`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗄️ 1. Publish a first base image

```bash
mkdir essai-epingle
cd essai-epingle
```

Everything happens in a practice folder.

```bash
docker run -d --name essai-socle-depot -p 127.0.0.1:15099:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

A **registry** is the server where images are published. This one only listens on your machine.

This image plays the shared base.

```bash
nano Dockerfile.socle
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN echo ancien > /version
```

```bash
docker build -q -f Dockerfile.socle -t 127.0.0.1:15099/essai-socle:stable .
docker push 127.0.0.1:15099/essai-socle:stable
```

```text
sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
The push refers to repository [127.0.0.1:15099/essai-socle]
8712c5652e59: Pushed
44136fa355b3: Pushed
7b229517ed22: Pushed
cfdec2579790: Pushed
stable: digest: sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e size: 855
```

**Write down the digest.**

## 🔀 2. Someone moves the tag

```bash
sed -i 's/ancien/nouveau/' Dockerfile.socle
docker build -q -f Dockerfile.socle -t 127.0.0.1:15099/essai-socle:stable .
docker push -q 127.0.0.1:15099/essai-socle:stable
```

```text
sha256:a58da616e2d15995c48dabbddd0fcb4381228fb372ee56ea235436e456282b40
127.0.0.1:15099/essai-socle:stable
```

## 🎲 3. Build on the tag



```bash
nano Dockerfile
```

```dockerfile
FROM 127.0.0.1:15099/essai-socle:stable
CMD cat /version
```

```bash
docker build -q --pull -t essai-appli .
docker run --rm essai-appli
```

```text
sha256:131bc9af6821e9948214f943eae72c032d70720672e070ecfd7f00ef47795dad
nouveau
```

`--pull` asks the registry again. You get the new base without changing a line.

## 📌 4. Build on the digest

Replace the tag with the digest from step 1.

```bash
nano Dockerfile
```

```dockerfile
FROM 127.0.0.1:15099/essai-socle@sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
CMD cat /version
```

```bash
docker build -q --pull -t essai-appli .
docker run --rm essai-appli
```

```text
sha256:3fdc6176fdb5532238d4e510503c388f5fb0fd67f2ff752fe16442fc2c1fe631
ancien
```

The old base is back, whatever the tag does.

## 🧐 5. Check every use

```bash
grep -n FROM Dockerfile
```

```text
1:FROM 127.0.0.1:15099/essai-socle@sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
```

Every `FROM` line, and every `COPY --from=` naming an image, must carry a digest.

## 🧹 Clean up

```bash
docker rm -f essai-socle-depot
docker rmi essai-appli 127.0.0.1:15099/essai-socle:stable
cd
rm -r essai-epingle
```

The practice registry, images and folder are gone.

## 🎯 The challenge

Your turn: the same Dockerfile no longer finds the approved base.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-epingler-par-digest
```

Connect again to work:

```bash
dsoxlab run images-epingler-par-digest
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-epingler-par-digest
```
