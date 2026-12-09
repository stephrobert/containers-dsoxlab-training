# Question a running container

A container is running and you want to know what it does. You ask Docker, without
stopping it. You will question a web server, one question at a time.

Related page (French): [Inspect a running container](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/inspecter-un-conteneur/).

## 🔧 Before you start

```bash
dsoxlab run docker-inspecter-un-conteneur
```

You are connected to `docker.lab`. The `greffier` container belongs to the challenge: leave it alone during the course.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## ▶️ Start a practice server

```bash
docker run -d --name essai-web -e MODE=demo -p 8099:80 nginx:1.30-alpine
```

`-e` sets an environment variable. `-p 8099:80` links port 8099 of the machine to
port 80 of the container.

```bash
curl -I http://localhost:8099
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.8
...
```

## 📜 1. What did it print?

```bash
docker logs essai-web
```

You see it starting, then every visit. For the last line only:

```bash
docker logs --tail 1 essai-web
```

```text
172.17.0.1 - - [08/Dec/2026:19:52:01 +0000] "HEAD / HTTP/1.1" 200 0 "-" "curl/8.14.1" "-"
```

## 🚪 2. Which port does it answer on?

```bash
docker port essai-web
```

```text
80/tcp -> 0.0.0.0:8099
80/tcp -> [::]:8099
```

Left: the container port. Right: the machine address and port, IPv4 then IPv6.

## 🌐 3. What is its address?

`docker inspect` prints the whole record of the container, which is long. `--format`
picks one value by following its path in the record:

```bash
docker inspect essai-web --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

```text
172.17.0.2
```

`bridge` is the default network name. The same method reads the variables:

```bash
docker inspect essai-web --format '{{.Config.Env}}'
```

```text
[MODE=demo PATH=/usr/local/sbin:/usr/local/bin:... NGINX_VERSION=1.30.8 ...]
```

Variables are shown in clear text: do not put a password there.

## 📁 4. Which files did it change?

```bash
docker exec essai-web touch /tmp/essai.txt
docker diff essai-web
```

```text
C /etc
C /etc/nginx
...
A /run/nginx.pid
...
A /tmp/essai.txt
```

`A` means added, `C` means changed compared with the image.

## 📤 5. Copy a file out

```bash
docker cp essai-web:/etc/nginx/nginx.conf .
ls -l nginx.conf
```

```text
-rw-r--r-- 1 ansible ansible 644 Nov 19 20:38 nginx.conf
```

The file is copied into your current directory, without changing the container.

## 🧹 Cleanup

```bash
docker rm -f essai-web
docker rmi nginx:1.30-alpine
rm nginx.conf
```

## 🎯 The challenge

Your turn: an unknown container is running. Find what it announced and how to reach
it, and copy one of its files out, without stopping it.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-inspecter-un-conteneur
```

Connect again to work:

```bash
dsoxlab run docker-inspecter-un-conteneur
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-inspecter-un-conteneur
```
