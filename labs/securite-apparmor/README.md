# Limit accessible files with AppArmor

**AppArmor** is a kernel guard: a profile lists the files a program may open. **What is not written is denied.**

Related page: [Seccomp and AppArmor profiles for Docker containers](https://www.stephane-robert.info/en/docs/docker/seccomp-and-apparmor-profiles-for-docker-containers/).

## 🔧 Before you start

```bash
dsoxlab run securite-apparmor
```

The lab prepares a service in `/opt/dsoxlab-securite-apparmor`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔎 1. See the default profile

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /proc/1/attr/current
```

```text
docker-default (enforce)
```

Docker applies `docker-default`, in `enforce` mode (it really enforces its rules).

## 📝 2. A minimal profile

```bash
mkdir essai-chemins
cd essai-chemins
```

Everything happens in a practice folder.

We allow running programs and reading libraries, then reading **only** `/notes/public`. No `deny` rule: the rest is denied by omission.

```bash
nano profil
```

```dockerfile
#include <tunables/global>
profile essai-aa flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  signal (receive) peer=runc,
  /bin/** rix,
  /usr/bin/** rix,
  /lib/** mr,
  /usr/lib/** mr,
  /notes/ r,
  /notes/public r,
}
```

```bash
sudo apparmor_parser -r profil
```

`apparmor_parser -r` loads the profile into the kernel. Load it **before** starting a container that uses it.

## 📂 3. Two files, only one allowed

```bash
mkdir notes
echo ouvert > notes/public
echo cache > notes/secret
```

```bash
docker run --rm --security-opt apparmor=essai-aa -v ~/essai-chemins/notes:/notes:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'cat /notes/public; cat /notes/secret'
```

```text
ouvert
cat: can't open '/notes/secret': Permission denied
```

`public` can be read, `secret` is denied: `Permission denied`.

## 🔬 4. See the profile in the container

```bash
docker run -d --name essai-garde --security-opt apparmor=essai-aa alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-garde
```

```text
        "AppArmorProfile": "essai-aa",
```

Look for `AppArmorProfile`: the name of the applied profile.

## 🧹 5. Unload the profile

```bash
docker rm -f essai-garde
sudo apparmor_parser -R profil
sudo aa-status | grep -c essai-aa
```

```text
essai-garde
0
```

`-R` removes the profile from the kernel. The `0` confirms nothing is left.

## 🧹 Clean up

```bash
cd
rm -r essai-chemins
```

The profile and the practice folder are gone.

## 🎯 The challenge

Your turn: a service reads whatever it wants. Give it only what it needs.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-apparmor
```

Connect again to work:

```bash
dsoxlab run securite-apparmor
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-apparmor
```
