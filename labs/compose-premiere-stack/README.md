# Write your first Compose stack

**Compose** describes several containers in one file, `compose.yaml`, and starts them together. The set is called a **stack**.

Related page: [Describe an application with Compose: a first stack](https://www.stephane-robert.info/en/docs/docker/describe-an-application-with-compose/).

## 🔧 Before you start

```bash
dsoxlab run compose-premiere-stack
```

The lab prepares its images and the `/opt/lab-compose-first` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. Write the file

```bash
mkdir essai-pile
cd essai-pile
```

Everything happens in a practice folder.

`services` lists the containers, `image` what they run, `ports` what is opened on your machine, `networks` the network they share. Indentation matters: two spaces.

```bash
nano compose.yaml
```

```yaml
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    ports:
      - "127.0.0.1:8095:80"
    networks:
      - interne
  client:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    networks:
      - interne
networks:
  interne:
```

## ✅ 2. Check before starting

```bash
docker compose config --services
```

```text
client
web
```

If the file is badly written, Compose says so here.

## 🚀 3. Start

```bash
docker compose up -d
```

`-d` gives the prompt back. The project name is the folder name. To choose another, add `-p name` to **every** command.

```bash
docker compose ps
```

```text
NAME                  IMAGE                                                                                   COMMAND                  SERVICE   CREATED                  STATUS                  PORTS
essai-pile-client-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              client    Less than a second ago   Up Less than a second
essai-pile-web-1      nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   web       Less than a second ago   Up Less than a second   127.0.0.1:8095->80/tcp
```

## 📞 4. Services call each other by name

```bash
docker compose exec client wget -qO- http://web
```

```text
<title>Welcome to nginx!</title>
```

`exec` runs a command in the `client` service. The name `web` is enough: no need for its IP address.

## 🌍 5. From your machine

```bash
curl -s http://127.0.0.1:8095
```

```text
<title>Welcome to nginx!</title>
```

Only `web` publishes a port. `client` cannot be reached from outside.

## 📜 6. Read the logs

```bash
docker compose logs --tail 2 web
```

```text
web-1  | 172.19.0.2 - - [09/Dec/2026:04:31:51 +0000] "GET / HTTP/1.1" 200 896 "-" "Wget" "-"
web-1  | 172.19.0.1 - - [09/Dec/2026:04:31:51 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/8.14.1" "-"
```

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-pile
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: a two-service application to describe from scratch.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-premiere-stack
```

Connect again to work:

```bash
dsoxlab run compose-premiere-stack
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-premiere-stack
```
