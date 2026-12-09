# Limit what a service can consume

Without limits a single container can take the whole machine. Compose lets you cap each service.

Related page: [Limit resources and restarts of a Compose stack](https://www.stephane-robert.info/en/docs/docker/limit-resources-and-restarts-of-a-stack/).

## 🔧 Before you start

```bash
dsoxlab run compose-ressources
```

The lab prepares its images and the `/opt/lab-compose-resources` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Declare the limits

```bash
mkdir essai-limites
cd essai-limites
```

Everything happens in a practice folder.

`mem_limit` caps memory, `pids_limit` the number of processes, `cpus` the processor time (0.5 = half a core). `restart` says when to restart the container.

```bash
nano compose.yaml
```

```yaml
services:
  calcul:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    mem_limit: 64m
    pids_limit: 20
    cpus: 0.5
    restart: unless-stopped
```

```bash
docker compose up -d
```

## 📊 2. See the memory limit

```bash
docker stats --no-stream
```

```text
CONTAINER ID   NAME                     CPU %     MEM USAGE / LIMIT   MEM %     NET I/O      BLOCK I/O   PIDS
661301b064fd   essai-limites-calcul-1   0.00%     340KiB / 64MiB      0.52%     966B / 84B   0B / 0B     1
```

The `MEM USAGE / LIMIT` column shows the cap. `--no-stream` prints once and returns.

## 🐧 3. What the kernel enforces

```bash
docker compose exec calcul cat /sys/fs/cgroup/memory.max
docker compose exec calcul cat /sys/fs/cgroup/pids.max
docker compose exec calcul cat /sys/fs/cgroup/cpu.max
```

```text
67108864
20
50000 100000
```

Memory is in bytes. `cpu.max` reads « 50000 microseconds of processor out of 100000 ».

## 🐢 4. See the throttling

```bash
docker compose exec calcul sh -c 'timeout 3 sh -c "while :; do :; done"'
docker compose exec calcul cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 1618905
nr_throttled 30
throttled_usec 1494772
```

The loop runs for three seconds. `nr_throttled` counts how often the kernel held the container back.

## ⚠️ 5. Change without the file

```bash
docker update --memory 128m --memory-swap 128m essai-limites-calcul-1
docker compose up -d --force-recreate
docker compose exec calcul cat /sys/fs/cgroup/memory.max
```

```text
essai-limites-calcul-1
 Container essai-limites-calcul-1 Recreate
 Container essai-limites-calcul-1 Recreated
67108864
```

`docker update` is lost on recreation. The limit that lasts is the one in the file.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-limites
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: two services with no limits, one of them very greedy.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-ressources
```

Connect again to work:

```bash
dsoxlab run compose-ressources
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-ressources
```
