# Limit memory and processes

By default a container can take all the memory. You will set limits and read them where the kernel stores them.

Related page: [Namespaces and cgroups: measure a container's isolation](https://www.stephane-robert.info/en/docs/docker/measure-container-isolation/).

## 🔧 Before you start

```bash
dsoxlab run internes-cgroups-v2
```

The lab prepares the `mesure` and `libre` containers. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📊 1. See the usage

```bash
docker run -d --name essai-large alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker stats --no-stream essai-large
```

```text
e70dcf54aae3...
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O        BLOCK I/O   PIDS
e70dcf54aae3   essai-large   0.00%     336KiB / 9.712GiB   0.00%     1.25kB / 84B   0B / 0B     1
```

The `MEM USAGE / LIMIT` column compares used memory to the limit. Without a setting, the limit is all the machine memory.

## 🧢 2. Set a limit

```bash
docker run -d --name essai-borne --memory 64m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker stats --no-stream essai-borne
```

```text
fbb44c51d515...
CONTAINER ID   NAME          CPU %     MEM USAGE / LIMIT   MEM %     NET I/O      BLOCK I/O   PIDS
fbb44c51d515   essai-borne   0.00%     352KiB / 64MiB      0.54%     348B / 84B   0B / 0B     1
```

`--memory 64m` caps at 64 MiB.

## 📂 3. Read the limit on the kernel side

```bash
docker exec essai-borne cat /sys/fs/cgroup/memory.max
```

```text
67108864
```

A **cgroup** is the group where the kernel counts and limits resources. The value is in bytes: 64 × 1024 × 1024.

```bash
docker exec essai-large cat /sys/fs/cgroup/memory.max
```

```text
max
```

`max`: no limit.

## 🗺️ 4. The same file seen from the machine

```bash
ls -d /sys/fs/cgroup/system.slice/docker-*.scope
```

```text
/sys/fs/cgroup/system.slice/docker-e70dcf54aae3....scope
/sys/fs/cgroup/system.slice/docker-fbb44c51d515....scope
```

Each container has its folder. The long name is the **full** container ID, shown by `docker ps --no-trunc`.

```bash
docker ps --no-trunc --filter name=essai-borne
```

```text
CONTAINER ID                                                       IMAGE                                                                                   COMMAND        CREATED         STATUS         PORTS     NAMES
fbb44c51d515...   alpine:3.24.3@sha256:be2656061b53...   "sleep 3600"   2 seconds ago   Up 2 seconds             essai-borne
```

## 🔢 5. Limit processes

```bash
docker run -d --name essai-peu --pids-limit 20 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-peu cat /sys/fs/cgroup/pids.max
```

```text
4948d2b63b3d...
20
```

`--pids-limit` protects the machine from a program that creates processes endlessly.

## 💥 6. Exceed the limit

```bash
docker run --name essai-glouton --memory 32m --memory-swap 32m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a tail /dev/zero
docker ps -a --filter name=essai-glouton
```

```text
CONTAINER ID   IMAGE           COMMAND            CREATED        STATUS                                PORTS     NAMES
bca8c0462e42   alpine:3.24.3   "tail /dev/zero"   1 second ago   Exited (137) Less than a second ago             essai-glouton
```

`tail /dev/zero` fills memory endlessly. The kernel kills it: code `137`. `--memory-swap` equal to `--memory` forbids spilling to disk.

```bash
docker inspect essai-glouton
```

```text
            "OOMKilled": true,
```

The `OOMKilled` line confirms that memory ran out.

## 🧹 Clean up

```bash
docker rm -f essai-large essai-borne essai-peu essai-glouton
```

The practice containers are gone.

## 🎯 The challenge

Your turn: find the limits of two containers and cap a third one.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge internes-cgroups-v2
```

Connect again to work:

```bash
dsoxlab run internes-cgroups-v2
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check internes-cgroups-v2
```
