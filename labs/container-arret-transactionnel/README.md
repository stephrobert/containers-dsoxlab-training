# Stop a service without losing its work

`docker stop` warns first, then forces. You will see both, and what a program must do to finish its work.

Related page: [Read-only root filesystem, and a shutdown without data loss](https://www.stephane-robert.info/en/docs/docker/use-a-read-only-root-filesystem-and-stop-without-data-loss/).

## 🔧 Before you start

```bash
dsoxlab run container-arret-transactionnel
```

The lab prepares a service in `/opt/dsoxlab-container-arret-transactionnel`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📄 1. A small service that knows how to stop

Create this file. `trap fin TERM` means: when the `TERM` signal arrives, run `fin`. A signal is a message sent to a program.

```bash
nano essai-service.sh
```

```sh
fin() {
  echo "demande d'arrêt reçue"
  sleep 2
  echo "travail terminé"
  exit 0
}
trap fin TERM
echo "prêt"
while true; do sleep 1; done
```

## ✅ 2. The clean stop

```bash
docker run -d --name essai-propre -v "$PWD/essai-service.sh:/service.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh /service.sh
time docker stop essai-propre
```

```text
f0630d11122a...
essai-propre

real	0m3.158s
user	0m0.013s
sys	0m0.000s
```

```bash
docker logs essai-propre
docker ps -a --filter name=essai-propre
```

```text
prêt
demande d'arrêt reçue
travail terminé
CONTAINER ID   IMAGE           COMMAND            CREATED         STATUS                              PORTS     NAMES
f0630d11122a   alpine:3.24.3   "sh /service.sh"   3 seconds ago   Exited (0) Less than a second ago             essai-propre
```

`docker stop` sends `TERM`. The service finishes and exits with code `0`.

## ⏱️ 3. Not enough time

```bash
docker start essai-propre
sleep 2
docker stop -t 1 essai-propre
docker logs --tail 2 essai-propre
docker ps -a --filter name=essai-propre
```

```text
essai-propre
essai-propre
prêt
demande d'arrêt reçue
CONTAINER ID   IMAGE           COMMAND            CREATED         STATUS                                PORTS     NAMES
f0630d11122a   alpine:3.24.3   "sh /service.sh"   7 seconds ago   Exited (137) Less than a second ago             essai-propre
```

`-t 1` leaves one second only. Docker then forces with `KILL`: the last message is missing and the code is `137`.

## 🙉 4. A program that does not listen

```bash
docker run -d --name essai-sourd alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
time docker stop essai-sourd
docker ps -a --filter name=essai-sourd
```

```text
adf81bcabb9f...
essai-sourd

real	0m10.210s
user	0m0.009s
sys	0m0.009s
CONTAINER ID   IMAGE           COMMAND       CREATED          STATUS                                PORTS     NAMES
adf81bcabb9f   alpine:3.24.3   "sleep 600"   10 seconds ago   Exited (137) Less than a second ago             essai-sourd
```

`sleep`, the first process of the container, ignores `TERM`. Docker waits ten seconds, then forces.

## 🧊 5. A read-only container

```bash
docker run --rm --read-only alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /essai
```

```text
touch: /essai: Read-only file system
```

`--read-only` forbids writing inside the container.

```bash
docker run --rm --read-only -v essai-etat:/data alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo garde > /data/fichier'
docker run --rm -v essai-etat:/data alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /data/fichier
```

```text
garde
```

Only volumes stay writable: that is where the data goes.

## 🎛️ 6. Configure without rebuilding

```bash
docker run --rm -e MODE=essai alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a printenv MODE
```

```text
essai
```

`-e` passes a variable. The same image serves different settings.

## 🧹 Clean up

```bash
docker rm -f essai-propre essai-sourd
docker volume rm essai-etat
rm essai-service.sh
```

The practice containers, volume and file are gone.

## 🎯 The challenge

Your turn: a service loses a write at every stop.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-arret-transactionnel
```

Connect again to work:

```bash
dsoxlab run container-arret-transactionnel
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-arret-transactionnel
```
