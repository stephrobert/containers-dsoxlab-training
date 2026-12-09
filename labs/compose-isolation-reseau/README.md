# Separate services with networks

Two containers only talk if they share a network. Use it to open only the paths you need.

Related page: [Organize the networks of a Compose stack](https://www.stephane-robert.info/en/docs/docker/organize-the-networks-of-a-stack/).

## 🔧 Before you start

```bash
dsoxlab run compose-isolation-reseau
```

The lab prepares its images and the `/opt/lab-compose-net` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🗺️ 1. One service in the middle, two aside

```bash
mkdir essai-reseaux
cd essai-reseaux
```

Everything happens in a practice folder.

`accueil` is on three networks. `caisse` and `depot` have one each. `internal: true` makes a network with no way out.

```bash
nano compose.yaml
```

```yaml
services:
  accueil:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    ports:
      - "127.0.0.1:8096:80"
    networks: [devant, cote-caisse, cote-depot]
  caisse:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks: [cote-caisse]
  depot:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks: [cote-depot]
networks:
  devant:
  cote-caisse:
    internal: true
  cote-depot:
    internal: true
```

```bash
docker compose up -d
```

## ✅ 2. The front reaches both

```bash
docker compose exec accueil curl -sS -m 3 http://caisse
```

```text
<title>Welcome to nginx!</title>
```

```bash
docker compose exec accueil curl -sS -m 3 http://depot
```

```text
<title>Welcome to nginx!</title>
```

`-m 3` gives up after three seconds.

## 🚫 3. The two sides cannot see each other

```bash
docker compose exec caisse curl -sS -m 3 http://depot
```

```text
curl: (6) Could not resolve host: depot
```

The name `depot` does not even exist for `caisse`.

## 🌍 4. No way out from an internal network

```bash
docker compose exec caisse curl -sS -m 3 http://1.1.1.1
```

```text
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Could not connect to server
```

`caisse` cannot reach the Internet.

## 🔌 5. The published port

```bash
docker compose ps
```

```text
NAME                      IMAGE                                                                                  COMMAND                  SERVICE   CREATED        STATUS                  PORTS
essai-reseaux-accueil-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   accueil   1 second ago   Up Less than a second   127.0.0.1:8096->80/tcp
essai-reseaux-caisse-1    nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   caisse    1 second ago   Up Less than a second   80/tcp
essai-reseaux-depot-1     nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   depot     1 second ago   Up Less than a second   80/tcp
```

Only `accueil` has a `127.0.0.1:8096` address. It needs a non internal network (`devant`) for the port to be published.

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-reseaux
```

The practice stack and folder are gone.

## 🎯 The challenge

Your turn: three services, two of which must never talk.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-isolation-reseau
```

Connect again to work:

```bash
dsoxlab run compose-isolation-reseau
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-isolation-reseau
```
