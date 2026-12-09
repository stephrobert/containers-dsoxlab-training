# Remove the unneeded powers of a container

Root in a container does not have every power: Docker leaves it a small set, the **capabilities**. You can remove them and give back just one if needed.

Related page: [Harden the runtime: capabilities and privileges](https://www.stephane-robert.info/en/docs/devsecops/containers-iac/docker-security/).

## 🔧 Before you start

```bash
dsoxlab run securite-capabilities
```

The lab prepares a service in `/opt/dsoxlab-securite-capabilities`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔎 1. Read its powers

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep CapEff /proc/1/status
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep CapEff /proc/1/status
```

```text
CapEff:	00000000a80425fb
CapEff:	0000000000000000
```

`CapEff` is the list of active powers, written as a number. With `--cap-drop ALL` everything is zero.

## 🚫 2. A refused action

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
```

```text
reussi
chown: /f: Operation not permitted
```

Changing a file owner needs the `CHOWN` power. Without it: `Operation not permitted`.

## ➕ 3. Give back exactly that one

```bash
docker run --rm --cap-drop ALL --cap-add CHOWN alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
```

```text
reussi
```

Names are in capitals, without `CAP_`. To find the right one, run the failing action and look up which power it needs in `man 7 capabilities`.

## 🔁 4. Another example: switch account

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a su -s /bin/sh nobody -c id
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a su -s /bin/sh nobody -c id
```

```text
uid=65534(nobody) gid=65534(nobody) groups=65534(nobody)
su: can't set groups: Operation not permitted
```

`su` needs two powers, `SETUID` and `SETGID`.

## 📝 5. In a Compose file

```bash
mkdir essai-pouvoirs
cd essai-pouvoirs
```

Everything happens in a practice folder.

`cap_drop` removes, `cap_add` gives back. In that order.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    cap_drop:
      - ALL
    cap_add:
      - CHOWN
```

```bash
docker compose up -d
sleep 1
docker compose exec worker grep CapEff /proc/1/status
```

```text
CapEff:	0000000000000001
```

A single power remains: the first (`CHOWN` is 1).

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-pouvoirs
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: a service that stops when you remove all its powers. Which one does it need?

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-capabilities
```

Connect again to work:

```bash
dsoxlab run securite-capabilities
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-capabilities
```
