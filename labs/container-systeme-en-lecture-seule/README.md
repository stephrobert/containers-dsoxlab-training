# Freeze a container's filesystem

If a program is hacked, it cannot install anything on a **read-only** system. Open for writing only the folders it needs.

Related page: [Read-only root filesystem, and a shutdown without data loss](https://www.stephane-robert.info/en/docs/docker/use-a-read-only-root-filesystem-and-stop-without-data-loss/).

## 🔧 Before you start

```bash
dsoxlab run container-systeme-en-lecture-seule
```

The lab prepares a service in `/opt/dsoxlab-container-systeme-en-lecture-seule`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## ✍️ 1. A normal container writes everywhere

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /essai && echo ecrit'
```

```text
ecrit
```

## 🔒 2. With --read-only

```bash
docker run --rm --read-only alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /essai'
```

```text
sh: can't create /essai: Read-only file system
```

`Read-only file system`.

## 🧰 3. Open a single folder

```bash
docker run --rm --read-only --tmpfs /run:size=4m,noexec,nosuid alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /run/f && echo ecrit && mount | grep " /run "'
```

```text
ecrit
tmpfs on /run type tmpfs (rw,nosuid,nodev,noexec,relatime,size=4096k,mode=755,inode64)
```

`--tmpfs` creates an in-memory folder. `size` caps it, `noexec` forbids running programs there, `nosuid` ignores setuid bits.

## 📐 4. The cap works

```bash
docker run --rm --read-only --tmpfs /run:size=1m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a dd if=/dev/zero of=/run/gros bs=1M count=2
```

```text
dd: error writing '/run/gros': No space left on device
2+0 records in
1+0 records out
1048576 bytes (1.0MB) copied, 0.000682 seconds, 1.4GB/s
```

The write stops at the cap: `No space left on device`.

## 📝 5. In a Compose file

```bash
mkdir essai-fige
cd essai-fige
```

Everything happens in a practice folder.

`read_only: true` freezes the root, `tmpfs` opens `/run`.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'while :; do date > /run/pouls; sleep 1; done'
    read_only: true
    tmpfs:
      - /run:size=4m,noexec,nosuid
```

```bash
docker compose up -d
sleep 2
docker compose exec worker cat /run/pouls
docker compose exec worker touch /interdit
```

```text
Wed Dec  9 04:48:57 UTC 2026
touch: /interdit: Read-only file system
```

The service writes its heartbeat in `/run`; anywhere else is denied.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-fige
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: a service whose whole root is writable although it only writes in one place.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-systeme-en-lecture-seule
```

Connect again to work:

```bash
dsoxlab run container-systeme-en-lecture-seule
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-systeme-en-lecture-seule
```
