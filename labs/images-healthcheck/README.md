# Know whether a container still works

`Up` only means the process runs. A **health check** is a command Docker repeats to know whether the service does its job.

Related page: [Test the contract of an image](https://www.stephane-robert.info/en/docs/docker/test-an-image-contract/).

## 🔧 Before you start

```bash
dsoxlab run images-healthcheck
```

The lab prepares a project in `/opt/lab-sante/appli`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🩺 1. Write a health check

```bash
mkdir essai-sonde
cd essai-sonde
```

Everything happens in a practice folder.

`--interval` is the time between two checks. `--retries` is the number of failures in a row before the container is declared unhealthy. The command succeeds: healthy. It fails: unhealthy.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
HEALTHCHECK --interval=2s --retries=2 CMD test -f /tmp/ok
CMD touch /tmp/ok && sleep 600
```

```bash
docker build -q -t essai-sonde:1 .
docker run -d --name essai-sante essai-sonde:1
```

```text
sha256:e0c3860e7e8b...
7f719e3e5d38...
```

## 🟢 2. Read the state

```bash
sleep 5
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED         STATUS                   PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   5 seconds ago   Up 5 seconds (healthy)             essai-sante
```

The `STATUS` column adds `(healthy)`.

## 🔴 3. Make it unhealthy

```bash
docker exec essai-sante rm /tmp/ok
sleep 8
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                      PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   14 seconds ago   Up 13 seconds (unhealthy)             essai-sante
```

`(unhealthy)`, yet the container is still `Up`. Docker does not restart it.

## 🔁 4. It becomes healthy again

```bash
docker exec essai-sante touch /tmp/ok
sleep 5
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                    PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   19 seconds ago   Up 18 seconds (healthy)             essai-sante
```

The check describes the current state.

## ⏱️ 5. Measure the age of a file

```bash
docker exec essai-sante sleep 3
docker exec essai-sante date +%s
docker exec essai-sante stat -c %Y /tmp/ok
```

```text
1796772348
1796772340
```

`date +%s` gives the current time in seconds, `stat -c %Y` the last change time of the file. The difference is its age. A file can exist and not have been updated for a long time.

## 🧹 Clean up

```bash
docker rm -f essai-sante
cd
rm -r essai-sonde
docker rmi essai-sonde:1
```

The practice container, image and folder are gone.

## 🎯 The challenge

Your turn: a service goes silent while its process still runs. Your check must see it.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-healthcheck
```

Connect again to work:

```bash
dsoxlab run images-healthcheck
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-healthcheck
```
