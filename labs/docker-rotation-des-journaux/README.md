# Bound the log size of a container

Everything a container prints is kept on disk. **Rotation** splits the log into files and drops the oldest.

Related page: [Rotate Docker logs and reclaim disk space](https://www.stephane-robert.info/en/docs/docker/rotate-docker-logs-and-reclaim-disk-space/).

## 🔧 Before you start

```bash
dsoxlab run docker-rotation-des-journaux
```

The lab prepares its objects on `docker.lab`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗣️ 1. A chatty container, with a limit

```bash
docker run -d --name essai-borne --log-opt max-size=5k --log-opt max-file=2 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'seq 1 4000; sleep 600'
sleep 2
```

```text
60a06aa7dbf9...
```

`seq 1 4000` prints 4000 lines. `max-size` is the size of one file, `max-file` the number kept.

## ✂️ 2. The first lines are gone

```bash
docker logs essai-borne | head -n 3
docker logs essai-borne | tail -n 2
```

```text
3904
3905
3906
3999
4000
```

The log no longer starts at 1, but still ends at 4000.

## 📂 3. See the files

```bash
sudo ls -l /var/lib/docker/containers/$(docker ps -aq --no-trunc --filter name=essai-borne)
```

```text
-rw-r----- 1 root root 2250 Dec  9 04:42 60a06aa7dbf9...-json.log
-rw-r----- 1 root root 5015 Dec  9 04:42 60a06aa7dbf9...-json.log.1
```

`$( )` inserts the full container ID. Two `-json.log` files.

## 🔤 4. A typo is rejected

```bash
docker run --rm --log-opt max-siz=5k alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a true
```

```text
docker: Error response from daemon: unknown log opt 'max-siz' for json-file log driver

Run 'docker run --help' for more information
```

## ♻️ 5. Changing the limit means recreating

```bash
docker update --log-opt max-size=1k essai-borne
```

```text
unknown flag: --log-opt

Usage:  docker update [OPTIONS] CONTAINER [CONTAINER...]

Run 'docker update --help' for more information
```

Log settings are fixed at creation. Remove the container and run it again with the new options and the same other settings (labels included).

## 🧹 Clean up

```bash
docker rm -f essai-borne
```

The practice container is gone.

## 🎯 The challenge

Your turn: a service whose log can grow too large.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-rotation-des-journaux
```

Connect again to work:

```bash
dsoxlab run docker-rotation-des-journaux
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-rotation-des-journaux
```
