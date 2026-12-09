# Lifecycle: restarting is not recreating

A container goes through several states: running, paused, stopped. This course moves
it from one to another and shows what it keeps.

Related page (French): [Lifecycle, PID 1 and clean shutdown](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/).

## 🔧 Before you start

```bash
dsoxlab run docker-cycle-de-vie
```

You are connected to `docker.lab`. You work on `essai-` containers. Leave the others alone: they belong to the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## ▶️ 1. Start a container that keeps running

```bash
docker run -d --name essai-note alpine:3.24 sleep 600
```

`-d` runs it in the background, `--name` names it, `sleep 600` keeps it running for
ten minutes. The first time, Docker downloads the image.

Write a file inside it. `docker exec` runs a command **inside** a running container:

```bash
docker exec essai-note touch /note.txt
```

## ⏹️ 2. Stop

```bash
docker stop essai-note
docker ps -a --filter name=essai-
```

```text
CONTAINER ID   IMAGE         COMMAND       CREATED          STATUS                                PORTS     NAMES
4901bc3af286   alpine:3.24   "sleep 600"   10 seconds ago   Exited (137) Less than a second ago             essai-note
```

Stopping takes about ten seconds: `sleep` ignores the request and Docker forces it,
hence code `137`. The container is stopped but **still exists**. You can no longer run
commands in it:

```bash
docker exec essai-note ls /note.txt
```

```text
Error response from daemon: container 4901bc3af286... is not running
```

## 🔁 3. Start again

```bash
docker start essai-note
docker exec essai-note ls /note.txt
```

```text
essai-note
/note.txt
```

The file is there: `docker start` restarts **the same** container. `docker run` always
creates a new one, without your file.

## ⏸️ 4. Pause

```bash
docker pause essai-note
docker ps --filter name=essai-
```

```text
CONTAINER ID   IMAGE         COMMAND       CREATED          STATUS                           PORTS     NAMES
4901bc3af286   alpine:3.24   "sleep 600"   10 seconds ago   Up Less than a second (Paused)             essai-note
```

While paused, processes are frozen: neither stopped nor lost. To resume:

```bash
docker unpause essai-note
```

## 🔢 5. Read the exit code

When its command ends, the container keeps its **exit code**. `0` means no error. Here
the shell is told to exit with code `3`:

```bash
docker run --name essai-fin alpine:3.24 sh -c 'exit 3'
docker ps -a --filter name=essai-fin
```

```text
CONTAINER ID   IMAGE         COMMAND            CREATED        STATUS                              PORTS     NAMES
b6981b820181   alpine:3.24   "sh -c 'exit 3'"   1 second ago   Exited (3) Less than a second ago             essai-fin
```

## 🧹 Cleanup

`-f` removes even a running container. Use it only on what you have just created.

```bash
docker rm -f essai-note essai-fin
docker rmi alpine:3.24
```

## 🎯 The challenge

Your turn: bring a container back without recreating it, pause one, and end another
with a given code.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-cycle-de-vie
```

Connect again to work:

```bash
dsoxlab run docker-cycle-de-vie
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-cycle-de-vie
```
