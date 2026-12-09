# Put a filter in front of the Docker API

A **proxy** receives requests in place of the daemon and only lets allowed ones through.

Related page: [Put a proxy in front of the Docker API](https://www.stephane-robert.info/en/docs/docker/put-a-proxy-in-front-of-the-docker-api/).

## 🔧 Before you start

```bash
dsoxlab run securite-socket-proxy
```

The lab prepares witness containers and the `/opt/dsoxlab-securite-socket-proxy` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🌐 1. A separate network

```bash
docker pull -q curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93
docker pull -q lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
```

Download both images in advance.

```bash
docker network create --internal essai-api
docker run -d --name essai-cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
```

```text
0f355436528b...
b721c2023884...
```

`--internal`: no way out. Only containers of this network will reach the proxy.

## 🛡️ 2. The proxy, everything closed

```bash
docker run -d --name essai-relais --network essai-api \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

Only the proxy gets the socket. No port is published.

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/json
```

```text
403
```

`403`: forbidden. `-w` prints the response code.

## 📖 3. Allow reading containers

```bash
docker rm -f essai-relais
docker run -d --name essai-relais --network essai-api -e CONTAINERS=1 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/json
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/images/json
```

```text
200
403
```

Containers yes (`200`), images no (`403`).

## ✋ 4. Stopping stays forbidden

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/essai-cible/stop
```

```text
403
```

## ⏹️ 5. Allow stopping only

```bash
docker rm -f essai-relais
docker run -d --name essai-relais --network essai-api -e CONTAINERS=1 -e ALLOW_STOP=1 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/essai-cible/stop
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/create
```

```text
204
403
```

Stopping passes (`204`), creation stays refused (`403`).

## ⚠️ 6. The limit

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/essai-relais/json
```

```text
200
```

Reading containers also gives their full configuration, environment variables included. A proxy filters paths, not content.

## 🧹 Clean up

```bash
docker rm -f essai-relais essai-cible
docker network rm essai-api
```

The practice containers and network are gone.

## 🎯 The challenge

Your turn: a tool must list and stop, nothing more.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-socket-proxy
```

Connect again to work:

```bash
dsoxlab run securite-socket-proxy
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-socket-proxy
```
