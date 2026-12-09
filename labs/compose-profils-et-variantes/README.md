# Variants, and services on demand

A **profile** sets a service aside: it only starts when asked.

Related page: [Development and deployment: explicit variants](https://www.stephane-robert.info/en/docs/docker/development-and-deployment-variants/).

## 🔧 Before you start

```bash
dsoxlab run compose-profils-et-variantes
```

The lab prepares its images and the `/opt/lab-variantes` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. The base and the variant

```bash
mkdir essai-variantes
cd essai-variantes
```

Everything happens in a practice folder.

The base publishes no port.

```bash
nano compose.yaml
```

```yaml
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    environment:
      NIVEAU: base
```

The variant publishes a port and adds an `outil` service under the `entretien` profile. It does not repeat the `web` image.

```bash
nano compose.recette.yaml
```

```yaml
services:
  web:
    ports:
      - "127.0.0.1:8103:80"
  outil:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    profiles: [entretien]
```

## 🔍 2. List the services

```bash
docker compose -f compose.yaml -f compose.recette.yaml config --services
```

```text
web
```

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien config --services
```

```text
outil
web
```

`outil` only shows up with its profile.

## 🚀 3. Start without the profile

```bash
docker compose -f compose.yaml -f compose.recette.yaml up -d
docker compose -f compose.yaml -f compose.recette.yaml ps
```

```text
NAME                    IMAGE                                                                                  COMMAND                  SERVICE   CREATED                  STATUS                  PORTS
essai-variantes-web-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   web       Less than a second ago   Up Less than a second   127.0.0.1:8103->80/tcp
```

Only `web` runs.

## 🧰 4. Run the tool when needed

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien run --rm outil echo entretien-fait
```

```text
entretien-fait
```

`run --rm` runs the service once then removes it.

## 🔒 5. The base did not change

```bash
docker compose -f compose.yaml config
```

```text
name: essai-variantes
services:
  web:
    environment:
      NIVEAU: base
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks:
      default: null
networks:
  default:
    name: essai-variantes_default
```

Without the variant: no port, no tool.

## 🧹 Clean up

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien down
cd
rm -r essai-variantes
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: a staging and a production from a file you may not edit.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-profils-et-variantes
```

Connect again to work:

```bash
dsoxlab run compose-profils-et-variantes
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-profils-et-variantes
```
