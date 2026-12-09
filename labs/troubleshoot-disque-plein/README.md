# Free a full space without recreating the container

When a folder is full, find **what fills it**, delete the guilty file and keep everything else.

Related page: [Rotate Docker logs and reclaim disk space](https://www.stephane-robert.info/en/docs/docker/rotate-docker-logs-and-reclaim-disk-space/).

## 🔧 Before you start

```bash
dsoxlab run troubleshoot-disque-plein
```

The lab prepares a service in `/opt/dsoxlab-troubleshoot-disque-plein`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧱 1. A small in-memory space

```bash
docker run -d --name essai-plein --tmpfs /coffre:size=4m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-plein sh -c 'echo precieux > /coffre/recu.txt'
```

```text
a87aeab07aba...
```

`--tmpfs` creates a 4 MB in-memory folder. We store a receipt to keep in it.

## 🍰 2. Fill it

```bash
docker exec essai-plein dd if=/dev/zero of=/coffre/remplissage bs=1M count=10
```

```text
dd: error writing '/coffre/remplissage': No space left on device
4+0 records in
3+0 records out
4190208 bytes (4.0MB) copied, 0.001400 seconds, 2.8GB/s
```

`dd` writes zeros. It stops when the space is full: `No space left on device`.

## 🚨 3. The symptom

```bash
docker exec essai-plein sh -c 'echo test > /coffre/nouveau'
```

```text
sh: write error: No space left on device
```

Nothing can be written any more.

## 🔎 4. Find what takes the space

```bash
docker exec essai-plein df -h /coffre
docker exec essai-plein ls -l /coffre
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.0M      4.0M         0 100% /coffre
total 4096
-rw-r--r--    1 root     root             0 Dec  9 04:52 nouveau
-rw-r--r--    1 root     root             9 Dec  9 04:52 recu.txt
-rw-r--r--    1 root     root       4190208 Dec  9 04:52 remplissage
```

`df` shows 100 % usage. `ls -l` gives each file size: only one is huge.

## 🧹 5. Delete only that one

```bash
docker exec essai-plein rm /coffre/remplissage
docker exec essai-plein df -h /coffre
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.0M      4.0K      4.0M   0% /coffre
```

The space is back. No need to recreate the container or enlarge anything.

## ✅ 6. The rest is intact

```bash
docker exec essai-plein cat /coffre/recu.txt
docker exec essai-plein sh -c 'echo test > /coffre/nouveau && echo ecriture-ok'
```

```text
precieux
ecriture-ok
```

## 🧹 Clean up

```bash
docker rm -f essai-plein
```

The practice container is gone.

## 🎯 The challenge

Your turn: a service can no longer write in its space. Free it without losing anything.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge troubleshoot-disque-plein
```

Connect again to work:

```bash
dsoxlab run troubleshoot-disque-plein
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check troubleshoot-disque-plein
```
