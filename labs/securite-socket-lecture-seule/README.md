# Mounting the socket read-only does not protect

`:ro` prevents changing the socket **file**. It does not prevent **sending orders** through it.

Related page: [Remove direct access to the Docker daemon](https://www.stephane-robert.info/en/docs/docker/remove-direct-access-to-the-docker-daemon/).

## 🔧 Before you start

```bash
dsoxlab run securite-socket-lecture-seule
```

The lab prepares the `dsoxlab-socket-readonly` and `dsoxlab-socket-temoin` containers. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🎯 1. A target

```bash
docker pull -q curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93
```

Download the `curl` image in advance.

```bash
docker run -d --name essai-cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker ps --filter name=essai-cible
```

```text
829afa79216e...
CONTAINER ID   IMAGE           COMMAND       CREATED                  STATUS                  PORTS     NAMES
829afa79216e   alpine:3.24.3   "sleep 600"   Less than a second ago   Up Less than a second             essai-cible
```

## 💣 2. Stop it despite :ro

```bash
docker run --rm --user root -v /var/run/docker.sock:/var/run/docker.sock:ro curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -X POST --unix-socket /var/run/docker.sock http://localhost/containers/essai-cible/stop
```

`--unix-socket` makes `curl` talk to the daemon. `-X POST` sends an order.

```bash
docker ps -a --filter name=essai-cible
```

```text
CONTAINER ID   IMAGE           COMMAND       CREATED          STATUS                                PORTS     NAMES
829afa79216e   alpine:3.24.3   "sleep 600"   11 seconds ago   Exited (137) Less than a second ago             essai-cible
```

The target is stopped.

## 🔎 3. Find who mounts the socket

```bash
docker run -d --name essai-outil -v /var/run/docker.sock:/var/run/docker.sock:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-outil
```

```text
                "Source": "/var/run/docker.sock",
                "Destination": "/var/run/docker.sock",
                "RW": false,
```

Look at the `Mounts` section. `RW: false` protects nothing.

## 🧹 4. The fix: do not give the socket

```bash
docker rm -f essai-outil
docker run -d --name essai-outil alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-outil ls /var/run/docker.sock
```

```text
essai-outil
23b58c3b8392...
ls: /var/run/docker.sock: No such file or directory
```

A mount cannot be removed from a container: delete it and recreate it without.

## 🕵️ 5. It can come in through its folder

```bash
docker run --rm -v /var/run:/hote:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls -l /hote/docker.sock
```

```text
srw-rw----    1 root     989              0 Dec  9 04:41 /hote/docker.sock
```

Mounting the parent folder also gives the socket. Check every mount.

## 🧹 Clean up

```bash
docker rm -f essai-cible essai-outil
```

The practice containers are gone.

## 🎯 The challenge

Your turn: watch the witness get stopped, then take the power away from the container.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-socket-lecture-seule
```

Connect again to work:

```bash
dsoxlab run securite-socket-lecture-seule
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-socket-lecture-seule
```
