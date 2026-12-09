# Three different access denials

"A permission problem" covers several causes. The exact message tells them apart.

Related page: [Docker volume permissions: three common causes of an access denied](https://www.stephane-robert.info/en/docs/docker/volume-permissions/).

## 🔧 Before you start

```bash
dsoxlab run troubleshoot-permission-refusee
```

The lab prepares the `perm-a`, `perm-b`, `perm-c` containers and a control one. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🚧 1. The read-only mount

```bash
mkdir essai-partage
docker run --rm -v "$PWD/essai-partage:/ref:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /ref/f
```

```text
touch: /ref/f: Read-only file system
```

`Read-only file system`: the mount refuses. No `chmod` will change that.

## 👤 2. The folder permissions

```bash
docker run --rm --user 3001 -v "$PWD/essai-partage:/donnees" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /donnees/f
```

```text
touch: /donnees/f: Permission denied
```

`Permission denied`: the mount allows writing, the permissions refuse.

```bash
ls -ldn essai-partage
```

```text
drwxrwxr-x 2 1001 1001 4096 Dec  8 23:07 essai-partage
```

The third field is the owner number: it is not 3001.

```bash
sudo chown 3001 essai-partage
docker run --rm --user 3001 -v "$PWD/essai-partage:/donnees" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /donnees/f
ls -ln essai-partage
```

```text
total 0
-rw-r--r-- 1 3001 0 0 Dec  8 23:07 f
```

Giving the folder to the container user is enough, without opening it to everyone.

## 🔍 3. Tell them apart in the record

```bash
docker run -d --name essai-montage -v "$PWD/essai-partage:/ref:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-montage
```

```text
                "Destination": "/ref",
                "Mode": "ro",
                "RW": false,
```

In `Mounts`, the `RW` line says whether the mount allows writing.

## ⛔ 4. A non executable program

Create this small script.

```bash
nano essai-script.sh
```

```sh
#!/bin/sh
echo salut
```

```bash
docker run --rm -v "$PWD/essai-script.sh:/script.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "/script.sh": permission denied

Run 'docker run --help' for more information
```

Here the container does not even start: the execute permission is missing.

```bash
chmod +x essai-script.sh
docker run --rm -v "$PWD/essai-script.sh:/script.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
salut
```

## 🧹 Clean up

```bash
docker rm -f essai-montage
sudo rm -r essai-partage
rm essai-script.sh
```

The practice container and files are gone.

## 🎯 The challenge

Your turn: three containers hit a denial, for three causes.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge troubleshoot-permission-refusee
```

Connect again to work:

```bash
dsoxlab run troubleshoot-permission-refusee
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check troubleshoot-permission-refusee
```
