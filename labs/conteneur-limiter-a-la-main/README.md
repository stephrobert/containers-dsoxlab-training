# Limit a container with cgroups

A **cgroup** is a group of processes to which the kernel applies caps: memory, number of tasks, CPU. You create it with `mkdir` and tune it by writing to files.

Related page: [Limit a container: cgroups v2 and capabilities](https://www.stephane-robert.info/en/docs/docker/limit-a-container/).

## 🔧 Before you start

```bash
dsoxlab run conteneur-limiter-a-la-main
```

You work on `oci.lab`, a Debian 13 with no container engine. The lab prepares `/srv/quai` for the challenge: **do not touch it during the course**. Here everything happens in `essai-*` folders and objects.

Outputs captured on a Debian 13 (kernel 6.12), on 9 December 2026. Process numbers and durations will differ.

## 🔎 1. Where your shell lives

```bash
cat /proc/self/cgroup
```

```text
0::/user.slice/user-1001.slice/session-145.scope
```

Every process already sits in a cgroup. Here systemd put your session in `user.slice`.

```bash
cat /sys/fs/cgroup/cgroup.subtree_control
```

```text
cpuset cpu io memory hugetlb pids rdma misc
```

The controllers the root passes down to its groups. We will use `cpu`, `memory` and `pids`.

## 📁 2. Create a cgroup and cap the tasks

```bash
sudo mkdir /sys/fs/cgroup/essai-a
ls /sys/fs/cgroup/essai-a | grep -E '^(memory.max|pids.max|cpu.max)$'
```

```text
cpu.max
memory.max
pids.max
```

The folder fills itself with tuning files: one per cap.

```bash
echo 5 | sudo tee /sys/fs/cgroup/essai-a/pids.max
cat /sys/fs/cgroup/essai-a/pids.max
```

```text
5
5
```

`pids.max`: no more than 5 processes in this group. `sudo tee` writes to a file only root can change.

## 🚚 3. Put a process in the group

```bash
sleep 600 > /dev/null 2>&1 &
echo $! | sudo tee /sys/fs/cgroup/essai-a/cgroup.procs
```

```text
48166
```

`$!` is the number of the last background process. Writing it to `cgroup.procs` moves it into the group.

```bash
cat /proc/$!/cgroup
cat /sys/fs/cgroup/essai-a/pids.current
```

```text
0::/essai-a
1
```

The process is now in `/essai-a`, and the group counts one.

## 💥 4. Stop everything at once

```bash
echo 1 | sudo tee /sys/fs/cgroup/essai-a/cgroup.kill
sleep 1
cat /sys/fs/cgroup/essai-a/cgroup.procs
```

```text
1
```

Writing `1` to `cgroup.kill` kills every process of the group without hunting them one by one. The group is empty afterwards.

## 🧠 5. Cap memory

```bash
sudo mkdir /sys/fs/cgroup/essai-b
echo 20M | sudo tee /sys/fs/cgroup/essai-b/memory.max
echo 0 | sudo tee /sys/fs/cgroup/essai-b/memory.swap.max
```

```text
20M
0
```

20 MB of memory and `0` swap: the group cannot spill to disk.

```bash
sudo sh -c 'echo $$ > /sys/fs/cgroup/essai-b/cgroup.procs; exec tail /dev/zero'
echo "code : $?"
```

```text
code : 137
```

The shell first joins the group, then becomes `tail`, which swallows memory endlessly. The kernel kills it: code `137`.

```bash
grep oom_kill /sys/fs/cgroup/essai-b/memory.events
```

```text
oom_kill 1
```

`oom_kill 1`: the kernel killed one process of this group. This is the trace to read afterwards.

## ⏱️ 6. Cap the CPU

```bash
sudo mkdir /sys/fs/cgroup/essai-c
echo "30000 100000" | sudo tee /sys/fs/cgroup/essai-c/cpu.max
```

```text
30000 100000
```

Two numbers: 30,000 µs of CPU every 100,000 µs, that is 30% of one core.

```bash
sudo sh -c 'echo $$ > /sys/fs/cgroup/essai-c/cgroup.procs; exec timeout 3 yes > /dev/null'
grep -E 'usage_usec|nr_throttled' /sys/fs/cgroup/essai-c/cpu.stat
```

```text
usage_usec 933086
nr_throttled 31
```

`yes` tries to take a whole core for 3 seconds. `usage_usec` shows what it could use: about 30% of 3 seconds, that is 900,000 µs.

## 🔒 7. Take a power away from root

```bash
sudo unshare --uts hostname essai-nom
echo "code : $?"
```

```text
code : 0
```

`unshare --uts` gives the program its own host name: the real one is untouched. Root has the `CAP_SYS_ADMIN` power, so the change works (code `0`).

```bash
sudo unshare --uts setpriv --bounding-set=-sys_admin hostname essai-nom
echo "code : $?"
```

```text
hostname: you must be root to change the host name
code : 1
```

`setpriv --bounding-set=-sys_admin` removes that power before running `hostname`. Even root can no longer change the name.

## 🧹 Clean up

```bash
sudo rmdir /sys/fs/cgroup/essai-a /sys/fs/cgroup/essai-b /sys/fs/cgroup/essai-c
```

The three practice cgroups are gone (`rmdir` only removes an empty group).

## 🎯 The challenge

Your turn: contain a hand-made container, with its caps, with no engine at all.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge conteneur-limiter-a-la-main
```

Connect again to work:

```bash
dsoxlab run conteneur-limiter-a-la-main
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check conteneur-limiter-a-la-main
```
