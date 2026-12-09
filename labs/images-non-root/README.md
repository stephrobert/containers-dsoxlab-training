# Run an image without root

`USER` changes the container user. It grants no rights on files: that part is yours.

Related page: [User and permissions in an image (in French)](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/utilisateur-et-permissions/).

## 🔧 Before you start

```bash
dsoxlab run images-non-root
```

The lab prepares a project in `/opt/lab-nonroot/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 👑 1. By default you are root

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
```

```text
uid=0(root) gid=0(root) groups=0(root),0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
```

`uid=0` is the number of root.

## 🧱 2. Add USER and watch it break

```bash
mkdir essai-droits
cd essai-droits
```

Everything happens in a practice folder.

`USER 30100` picks the user by number. `CMD` is the command run at start.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN mkdir /notes
USER 30100
CMD touch /notes/a.txt && echo ecrit
```

```bash
docker build -q -t essai-droits:1 .
docker run --rm essai-droits:1
```

```text
sha256:194ed6c220f7...
touch: /notes/a.txt: Permission denied
```

The `/notes` folder was created by root, before `USER`. User 30100 cannot write in it.

## 🔑 3. Give the folder to the right user

`chown 30100` makes this user the owner of the folder. Do it before `USER`.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN mkdir /notes && chown 30100 /notes
USER 30100
CMD touch /notes/a.txt && echo ecrit
```

```bash
docker build -q -t essai-droits:2 .
docker run --rm essai-droits:2
```

```text
sha256:347abd07cd6a...
ecrit
```

```bash
docker run --rm essai-droits:2 ls -ld /notes
```

```text
drwxr-xr-x    2 30100    root          4096 Dec  8 23:25 /notes
```

The third column is the owner. Other users cannot write (`r-x` at the end).

## 📄 4. Copy a file with the right owner

```bash
echo bonjour > message.txt
```

Without `--chown`, a copied file belongs to root.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --chown=30100 message.txt /notes/
USER 30100
```

```bash
docker build -q -t essai-droits:3 .
docker run --rm essai-droits:3 ls -l /notes
```

```text
sha256:199bafa41659...
total 4
-rw-rw-r--    1 30100    30100            8 Dec  8 23:25 message.txt
```

## 🔢 5. Why a number

```bash
docker image inspect essai-droits:3
```

```text
            "User": "30100",
```

The image declares `30100`. A tool can check it is not root without opening the image. With a name it could not.

## 🛠️ 6. Enter as root to troubleshoot

```bash
docker run -d --name essai-diag essai-droits:3 sleep 600
docker exec essai-diag id
docker exec -u 0 essai-diag id
```

```text
ac772669db75...
uid=30100 gid=0(root) groups=0(root)
uid=0(root) gid=0(root) groups=0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
```

`-u 0` runs the command as root whatever the image says. `USER` is a default, not a protection.

## 🧹 Clean up

```bash
docker rm -f essai-diag
cd
rm -r essai-droits
docker rmi essai-droits:1 essai-droits:2 essai-droits:3
```

The practice container, images and folder are gone.

## 🎯 The challenge

Your turn: an application must run without root and keep writing its log.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-non-root
```

Connect again to work:

```bash
dsoxlab run images-non-root
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-non-root
```
