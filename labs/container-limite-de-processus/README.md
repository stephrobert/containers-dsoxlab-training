# Limit the number of processes of a container

A program that multiplies endlessly can freeze the machine. `pids_limit` caps the number of processes in a container.

Related page: [Cap memory and the number of tasks](https://www.stephane-robert.info/en/docs/docker/cap-memory-and-tasks/).

## 🔧 Before you start

```bash
dsoxlab run container-limite-de-processus
```

The lab prepares a service in `/opt/dsoxlab-container-limite-de-processus`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Declare the limit

```bash
mkdir essai-processus
cd essai-processus
```

Everything happens in a practice folder.

`pids_limit: 16`: no more than 16 processes in this container. `init: true` adds a tiny process 1 that cleans up finished processes; without it they stay counted and the limit stays reached.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    init: true
    pids_limit: 16
```

```bash
docker compose up -d
```

## 🔎 2. Read the limit on the kernel side

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.max
```

```text
16
```

`pids.max` is the value actually enforced. A shell `ulimit` does not change it.

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.current /sys/fs/cgroup/pids.events
```

```text
3
max 0
```

`pids.current` is the current count. `max 0` in `pids.events`: the limit has never refused a process yet.

## 💥 3. Trigger a burst

```bash
docker compose exec worker sh -c 'for i in $(seq 24); do sleep 2 & done; wait'
sleep 4
```

```text
sh: can't fork: Resource temporarily unavailable
```

24 processes at once, the limit is 16: the last ones fail (`can't fork`). The `sleep 4` lets the remaining processes finish before we measure.

```bash
docker compose exec worker cat /sys/fs/cgroup/pids.events
```

```text
max 1
```

`max` went up: the kernel refused processes. This proves the limit works.

## 💚 4. The service survived

```bash
docker compose ps
```

```text
NAME                       IMAGE                                                                                   COMMAND       SERVICE   CREATED         STATUS         PORTS
essai-processus-worker-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"   worker    6 seconds ago   Up 6 seconds
```

The container still runs: only the extra processes were refused.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-processus
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: bring a service from 32 to 16 processes without losing its other limits.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-limite-de-processus
```

Connect again to work:

```bash
dsoxlab run container-limite-de-processus
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-limite-de-processus
```
