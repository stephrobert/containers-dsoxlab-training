# Who replaces variables, and when

In a `compose.yaml`, `${NAME}` is replaced by **Compose** before the container is created. The variables **of the container** are something else.

Related page: [Interpolation and environment files in Compose](https://www.stephane-robert.info/en/docs/docker/interpolation-and-environment-files/).

## 🔧 Before you start

```bash
dsoxlab run compose-resolution-des-variables
```

The lab prepares its images and the `/opt/lab-compose-vars` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📄 1. Three variable files

```bash
mkdir essai-variables
cd essai-variables
```

Everything happens in a practice folder.

```bash
echo 'IMAGE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a' > livraison.env
echo 'VERSION=2.0' >> livraison.env
echo 'VERSION=0.0-defaut' > .env
echo 'COULEUR=bleu' > runtime.env
echo 'MODE=ancien' >> runtime.env
```

`.env` is read automatically by Compose. `livraison.env` only when asked. `runtime.env` will be given to the container.

## 📝 2. The Compose file

`env_file` gives a whole file to the container. `environment` adds or **overrides** variables. `$$` leaves a `$` for the container shell: with a single one Compose would replace it.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: ${IMAGE}
    env_file:
      - runtime.env
    environment:
      MODE: essai
      VERSION: ${VERSION}
    command: sh -c 'echo "$$MODE $$VERSION $$COULEUR" > /tmp/bilan && sleep 600'
```

## 🪤 3. Without naming the file

```bash
docker compose config
```

```text
time="2026-12-09T04:32:02Z" level=warning msg="The \"IMAGE\" variable is not set. Defaulting to a blank string."
service "app" has neither an image nor a build context specified: invalid compose project
```

Compose only read `.env`, which has no `IMAGE`: it refuses. `config` shows the final result without starting anything.

## 🎯 4. With the right file

```bash
docker compose --env-file livraison.env config
```

```text
name: essai-variables
services:
  app:
    command:
      - sh
      - -c
      - echo "$$MODE $$VERSION $$COULEUR" > /tmp/bilan && sleep 600
    environment:
      COULEUR: bleu
      MODE: essai
      VERSION: "2.0"
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    networks:
      default: null
networks:
  default:
    name: essai-variables_default
```

`--env-file` replaces `.env`. Note that `MODE: essai` wins over `MODE=ancien`.

## ▶️ 5. Start and read

```bash
docker compose --env-file livraison.env up -d
sleep 1
docker compose --env-file livraison.env exec app cat /tmp/bilan
```

```text
essai 2.0 bleu
```

All three values reached the container.

## 🧹 Clean up

```bash
docker compose --env-file livraison.env down
cd
rm -r essai-variables
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: a stack that picks the wrong values.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-resolution-des-variables
```

Connect again to work:

```bash
dsoxlab run compose-resolution-des-variables
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-resolution-des-variables
```
