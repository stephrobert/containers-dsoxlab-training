# Who starts and who watches a container

Between the engine and the container there is a **runtime** that starts it and a **monitor** process (conmon for Podman, a *shim* for containerd) that then watches it. You can find them with `ps`.

Related page: [Runtime, engine, orchestrator](https://www.stephane-robert.info/en/docs/docker/runtime-engine-orchestrator/).

## 🔧 Before you start

```bash
dsoxlab run runtime-qui-appelle-qui
```

You work on `oci.lab`, a Debian 13 with no container engine. The lab prepares `/srv/reponses` for the challenge: **do not touch it during the course**. Here everything happens in `essai-*` folders and objects.

Outputs captured with Podman 5.4.2, conmon 2.1.12, crun 1.21, runc 1.5.2 and containerd 2.4.2 on a Debian 13, on 9 December 2026. Process numbers will differ.

## 🐙 1. A Podman container, runtime of your choice

```bash
sudo podman run -d --name essai-pod --runtime runc docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
```

```text
212bd12f8c6e...
```

`--runtime runc` asks Podman to hand the container to `runc`. Without it Podman uses `crun`.

```bash
sudo podman inspect essai-pod | jq '.[0].OCIRuntime, .[0].State.Pid, .[0].State.ConmonPid'
```

```text
"runc"
48457
48443
```

Podman itself tells the runtime, the container process (`Pid`) and its monitor's (`ConmonPid`).

## 👀 2. Find the monitor with ps

```bash
P=$(sudo podman inspect essai-pod | jq '.[0].State.Pid')
M=$(ps -o ppid= -p $P)
ps -o pid,comm -p $M
```

```text
    PID COMMAND
  48443 conmon
```

A container's parent is its monitor. `ps -o ppid= -p $P` gives the parent number of process `$P`.

```bash
ps -o args= -p $M | grep -o -e '-r /usr/bin/[a-z]*'
```

```text
-r /usr/bin/runc
```

The monitor's command line names the runtime it uses: `-r /usr/bin/runc`.

## 📦 3. A containerd container, in a namespace

```bash
sudo ctr -n essai images pull docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a > /dev/null 2>&1
sudo ctr -n essai run -d docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a essai-tache sleep 600
sudo ctr -n essai tasks ls
```

```text
TASK           PID      STATUS
essai-tache    48556    RUNNING
```

`ctr` is the containerd tool. `-n essai` selects a **namespace**: a containerd-specific name space that separates images and tasks.

```bash
sudo ctr tasks ls
```

```text
TASK    PID    STATUS
```

Without `-n`, `ctr` reads the `default` namespace: it is empty. This is why a task seems “missing”.

## 🛡️ 4. Find the shim

```bash
T=$(sudo ctr -n essai tasks ls | awk '/essai-tache/ {print $2}')
S=$(ps -o ppid= -p $T)
ps -o pid,comm -p $S
```

```text
    PID COMMAND
  48532 containerd-shim
```

Same method: the parent of the task is the containerd shim.

```bash
ps -o args= -p $S | grep -o -e '-namespace [a-z]*'
```

```text
-namespace essai
```

The shim carries the namespace in its command line.

## 🧹 Clean up

```bash
sudo ctr -n essai tasks kill -s KILL essai-tache
sleep 1
sudo ctr -n essai tasks delete essai-tache
sudo ctr -n essai containers delete essai-tache
sudo ctr -n essai images rm docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
sudo podman rm -f essai-pod
sudo podman rmi docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
```

The practice containers and images are gone.

## 🎯 The challenge

Your turn: one container per engine, the runtime imposed, and the number of each monitor.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge runtime-qui-appelle-qui
```

Connect again to work:

```bash
dsoxlab run runtime-qui-appelle-qui
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check runtime-qui-appelle-qui
```
