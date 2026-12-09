# Forbid a kernel call with seccomp

A program asks the kernel for everything through **system calls**. A **seccomp** profile lists those you refuse to a container.

Related page: [Seccomp and AppArmor profiles for Docker containers](https://www.stephane-robert.info/en/docs/docker/seccomp-and-apparmor-profiles-for-docker-containers/).

## 🔧 Before you start

```bash
dsoxlab run securite-seccomp
```

The lab prepares a service in `/opt/dsoxlab-securite-seccomp`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔎 1. See the default filter

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	2
```

`2`: a filter is active. Docker applies one by default. `0` would mean no filter.

## 📝 2. Write a profile

```bash
mkdir essai-appels
cd essai-appels
```

Everything happens in a practice folder.

Everything is allowed except `mkdir` and `mkdirat` (the two names for creating a folder). `SCMP_ACT_ERRNO` answers « denied » to the program.

```bash
nano profil.json
```

```json
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    {
      "names": ["mkdir", "mkdirat"],
      "action": "SCMP_ACT_ERRNO"
    }
  ]
}
```

## 🚫 3. Apply it

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a mkdir /tmp/a
```

```text
mkdir: can't create directory '/tmp/a': Operation not permitted
```

The file path is read on your machine, at start.

## ⚖️ 4. Other calls pass

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo ok > /tmp/f && cat /tmp/f'
```

```text
ok
```

## 🔬 5. Check the filter in the container

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	2
```

```bash
docker run --rm --security-opt seccomp=unconfined alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	0
```

`unconfined` removes every filter: avoid it. To harden a real service, start from a copy of Docker's default profile and **add** a block in `syscalls` for the call to refuse: everything that profile refused must stay refused.

## 🧹 Clean up

```bash
cd
rm -r essai-appels
```

The practice folder is gone.

## 🎯 The challenge

Your turn: refuse a single call to a service without weakening anything else.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-seccomp
```

Connect again to work:

```bash
dsoxlab run securite-seccomp
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-seccomp
```
