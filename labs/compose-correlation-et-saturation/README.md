# Follow a request and find the saturated service

Two reflexes: the same **request identifier** in every log, and reading the **processor throttling** of each container.

Related page: [Read logs and attribute saturation](https://www.stephane-robert.info/en/docs/docker/read-logs-and-attribute-saturation/).

## 🔧 Before you start

```bash
dsoxlab run compose-correlation-et-saturation
```

The lab prepares its images and the `/opt/dsoxlab-compose-correlation-et-saturation` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Two services writing to their log

```bash
mkdir essai-journaux
cd essai-journaux
```

Everything happens in a practice folder.

Each service writes one JSON line. The gateway wrongly includes a password. `cpus` gives each a quota.

```bash
nano compose.yaml
```

```yaml
services:
  passerelle:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 1
    command: sh -c 'echo "{\"composant\":\"passerelle\",\"request_id\":\"abc-123\",\"mot_de_passe\":\"secret-123\"}"; sleep 600'
  calculateur:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 0.25
    command: sh -c 'echo "{\"composant\":\"calculateur\",\"request_id\":\"abc-123\"}"; sleep 600'
```

```bash
docker compose up -d
sleep 1
docker compose logs
```

```text
calculateur-1  | {"composant":"calculateur","request_id":"abc-123"}
passerelle-1   | {"composant":"passerelle","request_id":"abc-123","mot_de_passe":"secret-123"}
```

## 🔗 2. Find a request

```bash
docker compose logs | grep abc-123
```

```text
passerelle-1  | {"composant":"passerelle","request_id":"abc-123","mot_de_passe":"secret-123"}
calculateur-1  | {"composant":"calculateur","request_id":"abc-123"}
```

`grep` keeps the lines containing the identifier. The request went through both services.

## 🙊 3. Remove the secret from the log

Only write the useful fields.

```bash
nano compose.yaml
```

```yaml
services:
  passerelle:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 1
    command: sh -c 'echo "{\"composant\":\"passerelle\",\"request_id\":\"abc-123\"}"; sleep 600'
  calculateur:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 0.25
    command: sh -c 'echo "{\"composant\":\"calculateur\",\"request_id\":\"abc-123\"}"; sleep 600'
```

```bash
docker compose up -d
sleep 1
docker compose logs | grep -c secret-123
```

```text
 Container essai-journaux-calculateur-1 Running
 Container essai-journaux-passerelle-1 Recreate
 Container essai-journaux-passerelle-1 Recreated
0
```

`0` lines: the recreated container starts with a fresh log.

## 🔥 4. Load both services

```bash
docker compose exec passerelle sh -c 'timeout 3 sh -c "while :; do :; done"'
docker compose exec calculateur sh -c 'timeout 3 sh -c "while :; do :; done"'
```

Each one loops for three seconds.

## 🌡️ 5. Read who was held back

```bash
docker compose exec passerelle cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 3064539
nr_throttled 0
throttled_usec 0
```

```bash
docker compose exec calculateur cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 821586
nr_throttled 31
throttled_usec 2311270
```

The calculator has a high `nr_throttled` and got much less time (`usage_usec`): it is the bottleneck.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-journaux
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: link the traces, protect the logs and set the quotas.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-correlation-et-saturation
```

Connect again to work:

```bash
dsoxlab run compose-correlation-et-saturation
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-correlation-et-saturation
```
