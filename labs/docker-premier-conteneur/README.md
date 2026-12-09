# Run, stop, remove: three different verbs

A stopped container still exists. That is the first surprise with Docker, and this
course shows it on practice containers. You work on the `docker.lab` machine.

Related page: [Run a Docker container](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/) (French).

## 🔧 Before you start

```bash
dsoxlab run docker-premier-conteneur
```

You are connected to `docker.lab`. The lab prepares an image, `lab-base:1.0`, and two containers: `vitrine` and
`rebut`. They belong to the challenge: **leave them alone during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs
and durations will differ.

## 👀 1. List containers

```bash
docker ps
```

```bash
docker ps -a
```

The first command shows **running** containers only: `vitrine`. With `-a` (*all*)
you also see stopped ones: `rebut` appears, in the `Exited` state.

## ▶️ 2. A container that stops right away

```bash
docker run --name essai-court lab-base:1.0 echo bonjour
```

```text
bonjour
```

`docker run` creates a container from an image and starts it. `--name` names it.
The words after the image are the command to run.

```bash
docker ps -a
```

`essai-court` is `Exited (0)`. A container lives as long as its command: `echo`
finished, so the container stops. `0` means no error.

```bash
docker logs essai-court
```

```text
bonjour
```

Its **logs** are everything its command printed. They stay readable after it stops.

## 🔁 3. A container that keeps running

```bash
docker run -d --name essai-long lab-base:1.0 sleep 600
docker ps
```

`sleep 600` waits ten minutes, so the container keeps running. `-d` (*detach*)
starts it in the background and gives you the terminal back.

## ⏸️ 4. Stop, then start again

```bash
docker stop essai-long
docker ps -a
```

Stopping takes about ten seconds: `sleep` ignores the request and Docker ends up
forcing it, hence exit code `137`. The container is stopped but **still there**.

```bash
docker start essai-long
```

The same container starts again, with its name and its files.

## 🪪 5. A name already taken

```bash
docker run --name essai-court lab-base:1.0 echo encore
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-court" is already in use by container "0aeb51683cf9...".
```

`essai-court` is stopped but keeps its name. To reuse the name, remove the container
first:

```bash
docker rm essai-court
docker run --name essai-court lab-base:1.0 echo encore
```

## 🗑️ 6. Remove

```bash
docker rm essai-long
```

```text
Error response from daemon: cannot remove container "essai-long": container is running: stop the container before removing or force remove
```

Docker refuses to remove a running container. Stop it first:

```bash
docker stop essai-long
docker rm essai-long essai-court
```

## 🧹 Check the cleanup

```bash
docker ps -a
```

No `essai-` container should remain. `vitrine` and `rebut` are still there.

## 🎯 The challenge

Your turn: three containers must end in three different states.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-premier-conteneur
```

Connect again to work:

```bash
dsoxlab run docker-premier-conteneur
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-premier-conteneur
```
