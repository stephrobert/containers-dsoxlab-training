# Why a container takes ten seconds to stop

A container that takes exactly ten seconds to stop is being killed. You will see it,
then fix two causes.

Related page (French): [Lifecycle, PID 1 and clean shutdown](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/).

## 🔧 Before you start

```bash
dsoxlab run container-signaux-et-pid-1
```

You are connected to `docker.lab`. During the course, leave `fragile` and `/opt/lab-signaux` alone: that is for the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## 🐢 1. A container that is slow to stop

The first process in a container has number 1. `docker stop` sends it a polite signal,
`SIGTERM`, waits ten seconds, then kills it.

```bash
docker run -d --name essai-sourd alpine:3.24 sleep 600
time docker stop essai-sourd
```

```text
essai-sourd
real    0m10.142s
```

```bash
docker inspect essai-sourd --format '{{.State.ExitCode}}'
```

```text
137
```

Ten seconds and code `137`: the container was **killed**. As process 1, `sleep` ignores
`SIGTERM`.

## 🧒 2. Add a small init

`--init` puts a program that forwards signals at number 1:

```bash
docker run -d --init --name essai-init alpine:3.24 sleep 600
docker top essai-init
```

```text
UID    PID    PPID   ...   CMD
root   1806   1779   ...   /sbin/docker-init -- sleep 600
root   1823   1806   ...   sleep 600
```

```bash
time docker stop essai-init
docker inspect essai-init --format '{{.State.ExitCode}}'
```

```text
essai-init
real    0m0.142s
143
```

Stopping is immediate. `143` means ended by `SIGTERM`.

## 📜 3. A script that holds the seat

Often a script prepares things, then starts the application.

```bash
mkdir ~/essai-signaux
cd ~/essai-signaux
```

```bash
nano demarrer.sh
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
#!/bin/sh
echo preparation
sleep 600
```

```bash
nano Dockerfile
```

Paste these lines, save with `Ctrl+O` then `Enter`, quit with `Ctrl+X`:

```text
FROM alpine:3.24
COPY --chmod=755 demarrer.sh /demarrer.sh
ENTRYPOINT ["/demarrer.sh"]
```

```bash
docker build -t essai-script:1 .
docker run -d --name essai-un essai-script:1
docker exec essai-un ps
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 {demarrer.sh} /bin/sh /demarrer.sh
    7 root      0:00 sleep 600
    8 root      0:00 ps
```

Number 1 is the **script**. Signals reach it, not `sleep`.

## 🔁 4. Hand over with `exec`

In `demarrer.sh`, change the last line to `exec sleep 600`. `exec` replaces the script
with the program, which takes over number 1.

```bash
nano demarrer.sh
docker build -t essai-script:2 .
docker run -d --name essai-deux essai-script:2
docker exec essai-deux ps
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 600
    7 root      0:00 ps
```

Preparation still happens and the application is process 1. An application that handles
`SIGTERM` will then stop cleanly.

## 🧹 Cleanup

```bash
docker rm -f essai-sourd essai-init essai-un essai-deux
docker rmi essai-script:1 essai-script:2
cd ~
rm -r ~/essai-signaux
```

## 🎯 The challenge

Your turn: an application that should stop cleanly does not. Find why and fix its image.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-signaux-et-pid-1
```

Connect again to work:

```bash
dsoxlab run container-signaux-et-pid-1
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-signaux-et-pid-1
```
