# Limit a container's memory

When a container exceeds its memory the kernel kills the offending process: this is the **OOM kill** (*out of memory*). It protects the rest of the machine.

Related page: [Cap memory and the number of tasks](https://www.stephane-robert.info/en/docs/docker/cap-memory-and-tasks/).

## 🔧 Before you start

```bash
dsoxlab run container-memoire-et-oom
```

The lab prepares a service in `/opt/dsoxlab-container-memoire-et-oom`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Declare memory and swap

```bash
mkdir essai-memoire
cd essai-memoire
```

Everything happens in a practice folder.

`mem_limit` caps memory. `memswap_limit` caps memory **and** swap; setting it equal to `mem_limit` forbids any swap.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    mem_limit: 32m
    memswap_limit: 32m
```

```bash
docker compose up -d
```

## 🔎 2. Read what the kernel enforces

```bash
docker compose exec worker cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.swap.max
```

```text
33554432
0
```

`33554432` bytes, that is 32 MiB, and `0` for swap.

## 🍽️ 3. Exceed the limit

```bash
docker compose exec worker tail /dev/zero
echo "code de sortie : $?"
```

```text
code de sortie : 137
```

`tail` tries to read an endless stream into memory. The kernel stops it silently; code `137` (128 + signal 9) says so.

## 📋 4. Read the counter

```bash
docker compose exec worker cat /sys/fs/cgroup/memory.events
```

```text
low 0
high 0
max 20
oom 1
oom_kill 1
oom_group_kill 0
```

`oom_kill 1`: one process was killed. The other lines count the times the limit was reached.

## 💚 5. The service stayed

```bash
docker compose ps
```

```text
NAME                     IMAGE                                                                                   COMMAND       SERVICE   CREATED                  STATUS                  PORTS
essai-memoire-worker-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"   worker    Less than a second ago   Up Less than a second
```

Only the process started by `exec` died, not the container. If it were the main process the container would stop (code `137`).

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-memoire
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: bring a service from 96 to 32 MiB, with no swap.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-memoire-et-oom
```

Connect again to work:

```bash
dsoxlab run container-memoire-et-oom
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-memoire-et-oom
```
