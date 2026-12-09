# Give a secret to a service

A password in an environment variable is easy to read. A Compose **secret** is a file that only the chosen service receives.

Related page: [Inject secrets, and know their limits](https://www.stephane-robert.info/en/docs/docker/inject-secrets-and-know-their-limits/).

## 🔧 Before you start

```bash
dsoxlab run compose-secrets
```

The lab prepares its images and the `/opt/lab-compose-secret` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗝️ 1. Two versions of a key

```bash
mkdir essai-secrets
cd essai-secrets
```

Everything happens in a practice folder.

```bash
mkdir coffre
echo cle-ancienne > coffre/v1.txt
echo cle-nouvelle > coffre/v2.txt
```

## 📝 2. Declare the secret

At the bottom, `secrets` says where the file is. In the service, `source` picks the secret and `target` its name in `/run/secrets/`.

```bash
nano compose.yaml
```

```yaml
services:
  agent:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    secrets:
      - source: jeton
        target: cle
secrets:
  jeton:
    file: ./coffre/v1.txt
```

```bash
docker compose up -d
docker compose exec agent cat /run/secrets/cle
```

```text
cle-ancienne
```

## 🔍 3. It is not in the variables

```bash
docker compose exec agent env
```

```text
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
HOSTNAME=556a8ef543cf
HOME=/root
```

No trace of the key.

## ✋ 4. Read only?

```bash
docker compose exec agent sh -c 'echo autre > /run/secrets/cle'
```

```text
sh: can't create /run/secrets/cle: Read-only file system
```

The file is mounted read only.

## 🔄 5. Rotate the key

Do not edit the old file: point to the new one. The old one stays for rolling back.

```bash
nano compose.yaml
```

```yaml
services:
  agent:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    secrets:
      - source: jeton
        target: cle
secrets:
  jeton:
    file: ./coffre/v2.txt
```

```bash
docker compose up -d
docker compose exec agent cat /run/secrets/cle
```

```text
 Container essai-secrets-agent-1 Running
cle-ancienne
```

Trap: `up -d` does not notice the file changed. The container is still running (`Running`) with the old key.

```bash
docker compose up -d --force-recreate
docker compose exec agent cat /run/secrets/cle
```

```text
 Container essai-secrets-agent-1 Recreate
 Container essai-secrets-agent-1 Recreated
cle-nouvelle
```

`--force-recreate` recreates the container, which reads the new key.

## ⚠️ 6. The limit

```bash
ls -l coffre
```

```text
total 8
-rw-rw-r-- 1 ansible ansible 13 Dec  9 04:32 v1.txt
-rw-rw-r-- 1 ansible ansible 13 Dec  9 04:32 v2.txt
```

The key stays in clear text on the machine. Protect that folder and never commit it to Git.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-secrets
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: two services, each with its own key.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-secrets
```

Connect again to work:

```bash
dsoxlab run compose-secrets
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-secrets
```
