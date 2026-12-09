# Keep the data when the container goes away

What a container writes inside itself disappears with it. You will see it, then store the data elsewhere, on practice objects.

Related page: [Docker volumes: keep your data and mount files](https://www.stephane-robert.info/en/docs/docker/keep-data-and-mount-files/).

## 🔧 Before you start

```bash
dsoxlab run donnees-volumes-et-montages
```

The lab prepares the `archive` container and the `coffre-donnees` volume. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 💨 1. The data leaves with the container

```bash
docker run -d --name essai-notes alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-notes sh -c 'echo bonjour > /tmp/note.txt'
docker exec essai-notes cat /tmp/note.txt
```

```text
3ba15cc2117e...
bonjour
```

```bash
docker rm -f essai-notes
docker run -d --name essai-notes alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-notes cat /tmp/note.txt
```

```text
essai-notes
131c344f6f6e...
cat: can't open '/tmp/note.txt': No such file or directory
```

Same name, but another container: the file is gone.

## 📤 2. Copy a file out before removing

```bash
docker exec essai-notes sh -c 'echo important > /tmp/note.txt'
docker cp essai-notes:/tmp/note.txt ./note.txt
cat note.txt
```

```text
important
```

`docker cp` copies a file from the container to the machine, or the other way. Do it **before** removing.

## 📦 3. A named volume

```bash
docker volume create essai-coffre
docker rm -f essai-notes
docker run -d --name essai-notes -v essai-coffre:/donnees alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker cp note.txt essai-notes:/donnees/note.txt
```

```text
essai-coffre
essai-notes
ffec5a279bb3...
```

`-v essai-coffre:/donnees` plugs the volume into the container folder `/donnees`.

```bash
docker rm -f essai-notes
docker run --rm -v essai-coffre:/donnees alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /donnees/note.txt
```

```text
essai-notes
important
```

The container is gone, the file is still in the volume. A second container, created only to read, proves it.

## 🔗 4. Show a folder of the machine

```bash
mkdir essai-config
echo 'langue=fr' > essai-config/app.conf
docker run --rm -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /etc/essai/app.conf
```

```text
langue=fr
```

With a path on the left it is a **bind mount**: the container sees the machine folder. `$PWD` is the folder you are in.

```bash
docker run --rm -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /etc/essai/autre
```

```text
touch: /etc/essai/autre: Read-only file system
```

`:ro` (*read only*) forbids the container to write there.

## ⚡ 5. A folder in memory

```bash
docker run --rm --tmpfs /cache alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /cache/essai && df -h /cache'
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.9G      4.0K      4.9G   0% /cache
```

`--tmpfs` creates a folder in RAM. It is erased when the container stops: use it for temporary files.

## 🪪 6. Read the mounts of a container

```bash
docker run -d --name essai-notes -v essai-coffre:/donnees -v "$PWD/essai-config:/etc/essai:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker inspect essai-notes
```

```text
        "Name": "/essai-notes",
                "Type": "json-file",
                "Name": "no",
                    "Name": "overlayfs"
        "Mounts": [
                "Type": "volume",
                "Name": "essai-coffre",
                "Source": "/var/lib/docker/volumes/essai-coffre/_data",
                "Destination": "/donnees",
                "RW": true,
                "Type": "bind",
                "Source": "/home/ansible/essai-config",
                "Destination": "/etc/essai",
                "RW": false,
```

The `Mounts` part of the record gives, for each mount, its type, source, destination and whether it is writable (`RW`).

## 🧹 Clean up

```bash
docker rm -f essai-notes
docker volume rm essai-coffre
rm -r essai-config note.txt
```

The practice container, volume and files are gone.

## 🎯 The challenge

Your turn: a service keeps its history in the wrong place. Save it first.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge donnees-volumes-et-montages
```

Connect again to work:

```bash
dsoxlab run donnees-volumes-et-montages
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check donnees-volumes-et-montages
```
