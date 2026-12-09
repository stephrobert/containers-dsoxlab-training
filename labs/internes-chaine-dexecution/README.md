# Who really starts a container?

`docker run` goes through several programs. You will find them among the machine processes.

Related page: [Who launches a container: Docker's execution chain](https://www.stephane-robert.info/en/docs/docker/container-execution-chain/).

## 🔧 Before you start

```bash
dsoxlab run internes-chaine-dexecution
```

The lab prepares the `maillon` container. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧩 1. The programs involved

```bash
docker version
```

```text
Server: Docker Engine - Community
 Engine:
  Version:          29.9.2
 containerd:
  Version:          v2.4.2
 runc:
  Version:          1.5.2
  Version:          0.19.0
```

The `Server` part lists the `Engine`, then `containerd` and `runc`.

```bash
ps -eo pid,ppid,comm | grep -E 'dockerd|containerd'
```

```text
    749       1 containerd
    761       1 dockerd
```

`dockerd` receives your commands. `containerd` manages containers. The `PPID` column gives the parent of each process.

## ▶️ 2. Start a container and look for it

```bash
docker run -d --name essai-chaine alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 5432
docker top essai-chaine
```

```text
4df8fad96587...
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                10566               10540               12                  23:05               ?                   00:00:00            sleep 5432
```

`PID` is the number of `sleep` on the machine, `PPID` that of its parent.

## 👪 3. Go up to the parent

```bash
ps -o pid,ppid,comm -p $(ps -o ppid= -p $(pgrep -f 'sleep 5432'))
```

```text
    PID    PPID COMMAND
  10540       1 containerd-shim
```

The parent is a `containerd-shim`. Each container has its own. `$( )` chains two lookups: the PID of `sleep`, then of its parent.

```bash
ps -ef | grep 'containerd-shim' | grep -v grep
```

```text
root       10540       1  0 23:05 ?        00:00:00 /usr/bin/containerd-shim-runc-v2 -namespace moby -id 4df8fad96587... -address /run/containerd/containerd.sock
```

The command line of each shim contains its container ID, after `-id`.

## 👻 4. And runc?

```bash
pgrep -a runc
```

Nothing: `runc` creates the container and exits. The shim stays.

## ➗ 5. One shim per container

```bash
docker run -d --name essai-chaine-bis alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 6543
pgrep -c -f containerd-shim
docker rm -f essai-chaine-bis
pgrep -c -f containerd-shim
```

```text
e72f5254d2b6...
2
essai-chaine-bis
1
```

`pgrep -c` counts. The number of shims follows the number of running containers.

## 🧹 Clean up

```bash
docker rm -f essai-chaine
```

The practice containers are gone.

## 🎯 The challenge

Your turn: find the full chain of two containers.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge internes-chaine-dexecution
```

Connect again to work:

```bash
dsoxlab run internes-chaine-dexecution
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check internes-chaine-dexecution
```
