# What is a container isolated from?

A container is an ordinary process that sees only part of the machine. You will look at the walls one by one, on a practice container.

Related page: [Namespaces and cgroups: measure a container's isolation](https://www.stephane-robert.info/en/docs/docker/measure-container-isolation/).

## 🔧 Before you start

```bash
dsoxlab run internes-namespaces
```

The lab prepares the `cloisonne` container. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 👀 1. What the container sees

```bash
docker run -d --name essai-cloison alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 4321
docker exec essai-cloison ps
```

```text
7227b8f1e891...
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 4321
    7 root      0:00 ps
```

Inside the container, `sleep` has PID 1 and there is almost nothing else. A PID is the number of a process.

## 🔭 2. What the machine sees

```bash
ps -ef | grep 'sleep 4321' | grep -v grep
```

```text
root        9287    9260 18 23:05 ?        00:00:00 sleep 4321
```

The same process exists on the machine, with another number (second column). Isolation works one way only.

```bash
docker top essai-cloison
```

```text
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                9287                9260                15                  23:05               ?                   00:00:00            sleep 4321
```

`docker top` gives this number directly, in the `PID` column.

## 🧱 3. Read the walls

```bash
sudo ls -l /proc/$(pgrep -f 'sleep 4321')/ns
```

```text
lrwxrwxrwx 1 root root 0 Dec  8 23:05 net -> net:[4026532372]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 pid -> pid:[4026532370]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 uts -> uts:[4026532367]
```

Each wall is called a **namespace**. The number in brackets identifies it. `$(pgrep -f ...)` finds the PID for you.

```bash
sudo ls -l /proc/1/ns
```

```text
lrwxrwxrwx 1 root root 0 Dec  8 23:05 net -> net:[4026531840]
lrwxrwxrwx 1 root root 0 Dec  8 23:03 pid -> pid:[4026531836]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 uts -> uts:[4026531838]
```

These belong to the first process of the machine. For `net`, `pid` and `uts` the numbers differ: the container has its own.

## 🏷️ 4. Its own host name

```bash
hostname
docker exec essai-cloison hostname
```

```text
docker.lab
7227b8f1e891
```

This is the `uts` wall: the container uses its ID as host name.

## 🌐 5. Remove a wall

```bash
docker run --rm --network host alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a hostname
docker run --rm --network host alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /sys/class/net
```

```text
docker.lab
br-e3f96b725201
docker0
enp1s0
lo
veth277f223
```

`--network host` removes the network wall: the container sees the network cards of the machine. Each removed wall gives more access.

## 👤 6. Who is root?

```bash
docker exec essai-cloison id -u
ps -o user= -p $(pgrep -f 'sleep 4321')
```

```text
0
root
```

`0` in the container and `root` on the machine: by default it is the same user. Hence the point of not running services as root.

## 🧹 Clean up

```bash
docker rm -f essai-cloison
```

The practice container is gone.

## 🎯 The challenge

Your turn: say exactly what a container is isolated from, and what it is not.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge internes-namespaces
```

Connect again to work:

```bash
dsoxlab run internes-namespaces
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check internes-namespaces
```
