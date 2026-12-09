# Run a task before starting the application

A **migration** prepares the database. It must finish successfully before the application starts.

Related page: [Startup, readiness and health](https://www.stephane-robert.info/en/docs/docker/startup-readiness-and-health/).

## 🔧 Before you start

```bash
dsoxlab run compose-tache-de-migration
```

The lab prepares its images and the `/opt/lab-compose-migrate` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Two services, one of them short-lived

```bash
mkdir essai-tache
cd essai-tache
```

Everything happens in a practice folder.

`preparer` does its job and stops. `restart: "no"` forbids restarting it. `service_completed_successfully`: `app` waits for it to finish with code 0.

```bash
nano compose.yaml
```

```yaml
services:
  preparer:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'mkdir -p /data/v1 && echo pret'
    restart: "no"
    volumes:
      - base:/data
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    volumes:
      - base:/data
    depends_on:
      preparer:
        condition: service_completed_successfully
volumes:
  base:
```

## 🚀 2. Start

```bash
docker compose up -d
docker compose ps -a
```

```text
 Container essai-tache-preparer-1 Waiting
 Container essai-tache-preparer-1 Exited
NAME                     IMAGE                                                                                   COMMAND                  SERVICE    CREATED        STATUS                              PORTS
essai-tache-app-1        alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              app        1 second ago   Up Less than a second
essai-tache-preparer-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sh -c 'mkdir -p /da…"   preparer   1 second ago   Exited (0) Less than a second ago
```

`preparer` is `Exited (0)`, `app` is `Up`. `-a` also shows stopped services.

## 🔁 3. Run it again without damage

```bash
docker compose run --rm --no-deps preparer
docker compose exec app ls /data
```

```text
pret
v1
```

`--no-deps` starts only this service. `mkdir -p` does not complain if the folder exists: the task can be run again.

## 💥 4. When the task fails

```bash
docker compose down
```

We force a failure.

```bash
nano compose.yaml
```

```yaml
services:
  preparer:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'exit 42'
    restart: "no"
    volumes:
      - base:/data
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    volumes:
      - base:/data
    depends_on:
      preparer:
        condition: service_completed_successfully
volumes:
  base:
```

```bash
docker compose up -d
```

```text
 Container essai-tache-preparer-1 Waiting
 Container essai-tache-preparer-1 Error service "preparer" didn't complete successfully: exit 42
service "preparer" didn't complete successfully: exit 42
```

Compose reports the failure.

```bash
docker compose ps -a
```

```text
NAME                     IMAGE                                                                                   COMMAND             SERVICE    CREATED        STATUS                               PORTS
essai-tache-app-1        alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"         app        1 second ago   Created
essai-tache-preparer-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sh -c 'exit 42'"   preparer   1 second ago   Exited (42) Less than a second ago
```

`app` did not start.

## 🧹 Clean up

```bash
docker compose down -v
cd
rm -r essai-tache
```

The practice stack, volume and folder are gone.

## 🎯 The challenge

Your turn: an application that refuses to start until its database is ready.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-tache-de-migration
```

Connect again to work:

```bash
dsoxlab run compose-tache-de-migration
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-tache-de-migration
```
