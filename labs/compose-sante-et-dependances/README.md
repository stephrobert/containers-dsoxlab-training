# Wait until a service is ready

A started container is not necessarily ready to answer. A **health check** verifies it, and Compose can wait for its green light.

Related page: [Startup, readiness and health](https://www.stephane-robert.info/en/docs/docker/startup-readiness-and-health/).

## 🔧 Before you start

```bash
dsoxlab run compose-sante-et-dependances
```

The lab prepares its images and the `/opt/lab-compose-health` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. A check and a wait

```bash
mkdir essai-sante
cd essai-sante
```

Everything happens in a practice folder.

The server takes five seconds to create the `/pret` page. `test` is the check, `interval` its pace, `retries` the failures allowed, `start_period` the grace time at start. `service_healthy` makes `appli` wait.

```bash
nano compose.yaml
```

```yaml
services:
  serveur:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    command: sh -c '(sleep 5; touch /usr/share/nginx/html/pret) & nginx -g "daemon off;"'
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/pret"]
      interval: 2s
      retries: 3
      start_period: 10s
  appli:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    depends_on:
      serveur:
        condition: service_healthy
```

## ⏳ 2. Start

```bash
docker compose up -d
```

```text
 Container essai-sante-serveur-1 Waiting
 Container essai-sante-serveur-1 Healthy
```

Compose shows `Waiting` then `Healthy` before starting `appli`.

```bash
docker compose ps
```

```text
NAME                    IMAGE                                                                                   COMMAND                  SERVICE   CREATED         STATUS                   PORTS
essai-sante-appli-1     alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              appli     5 seconds ago   Up Less than a second
essai-sante-serveur-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   serveur   5 seconds ago   Up 5 seconds (healthy)   80/tcp
```

## 🔴 3. The service is no longer ready

```bash
docker compose exec serveur rm /usr/share/nginx/html/pret
sleep 10
docker compose ps
```

```text
NAME                    IMAGE                                                                                   COMMAND                  SERVICE   CREATED          STATUS                      PORTS
essai-sante-appli-1     alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              appli     16 seconds ago   Up 10 seconds
essai-sante-serveur-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   serveur   16 seconds ago   Up 15 seconds (unhealthy)   80/tcp
```

`serveur` turns `unhealthy`. `appli` keeps running: the wait only applies at start.

## 📋 4. Understand the failure

```bash
docker compose exec serveur curl -sS -f http://localhost/pret
```

```text
curl: (22) The requested URL returned error: 404
```

Running the check by hand shows why it fails.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-sante
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: an application that starts before its service is ready.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-sante-et-dependances
```

Connect again to work:

```bash
dsoxlab run compose-sante-et-dependances
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-sante-et-dependances
```
