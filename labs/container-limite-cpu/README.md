# Limit the CPU of a container

There are two ways to limit the CPU: ration the time, or reserve cores. They do not look the same.

Related page: [Cap a container: CPU, ulimits and shared memory](https://www.stephane-robert.info/en/docs/docker/limit-a-container/).

## 🔧 Before you start

```bash
dsoxlab run container-limite-cpu
```

The lab prepares the `brideur` container. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧮 1. How many cores?

```bash
nproc
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a nproc
```

```text
4
4
```

`nproc` counts usable processors. Without a limit, the container sees all of the machine's.

## ⏳ 2. Ration the time

```bash
docker run -d --name essai-quart --cpus 0.25 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-quart cat /sys/fs/cgroup/cpu.max
```

```text
b2741e55dfce...
25000 100000
```

Two numbers: out of each 100,000 microsecond period, the container gets 25,000.

```bash
docker exec essai-quart nproc
```

```text
4
```

It still sees every core: `--cpus` limits time, not the view.

## 🔥 3. Put it under load

```bash
docker exec -d essai-quart sh -c 'while true; do :; done'
sleep 5
docker stats --no-stream essai-quart
```

```text
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O         BLOCK I/O   PIDS
b2741e55dfce   essai-quart   24.77%    532KiB / 9.712GiB   0.01%     2.01kB / 126B   0B / 0B     2
```

The loop asks for a whole core. `CPU %` stays near 25 %.

## 🚦 4. Count the throttling

```bash
docker exec essai-quart cat /sys/fs/cgroup/cpu.stat
```

```text
nr_periods 66
nr_throttled 64
throttled_usec 5008751
nr_bursts 0
```

`nr_throttled` counts the periods when the kernel paused the container. It proves the limit is acting.

## 📌 5. Reserve a core

```bash
docker run --rm --cpuset-cpus 0 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a nproc
```

```text
1
```

`--cpuset-cpus 0` allows core number 0 only: the container sees just one.

## 🧹 Clean up

```bash
docker rm -f essai-quart
```

The practice container is gone.

## 🎯 The challenge

Your turn: a capped service is slow, find out what it sees.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-limite-cpu
```

Connect again to work:

```bash
dsoxlab run container-limite-cpu
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-limite-cpu
```
