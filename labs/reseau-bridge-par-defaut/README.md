# The default network and what it does not do

Two containers started with no option can talk, but not in any way you like.

Related page (French): [Default network or your own?](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Before you start

```bash
dsoxlab run reseau-bridge-par-defaut
```

You are connected to `docker.lab`. During the course, leave `avant` and `arriere` alone: that is for the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## ▶️ Two containers

A web server, and a workstation you will call it from.

```bash
docker run -d --name essai-web nginx:1.30-alpine
docker run -d --name essai-poste alpine:3.24 sleep 600
```

With no option they join the default network, named `bridge`.

## 🏠 1. The server address

```bash
docker inspect essai-web --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

```text
172.17.0.2
```

## 🚪 2. The gateway

The gateway is the way out of the network. Ask the **network**:

```bash
docker network inspect bridge --format '{{(index .IPAM.Config 0).Gateway}}'
```

```text
172.17.0.1
```

`index ... 0` takes the first address setup of the network. That address belongs to the
machine itself, on an interface Docker created:

```bash
ip -brief address show docker0
```

```text
docker0          UP             172.17.0.1/16 ...
```

## 📞 3. Call by address

Use your own address. `wget` downloads the page, `-O` picks the file.

```bash
docker exec essai-poste wget -q -O /page.html http://172.17.0.2
docker exec essai-poste head -n 4 /page.html
```

```text
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
```

## ❌ 4. Call by name

```bash
docker exec essai-poste wget -q -O /page.html http://essai-web
```

```text
wget: bad address 'essai-web'
```

On the default network **names do not work**. Only addresses do, and they may change
when a container is recreated. The next lab fixes this.

## 🧹 Cleanup

```bash
docker rm -f essai-web essai-poste
docker rmi alpine:3.24 nginx:1.30-alpine
```

## 🎯 The challenge

Your turn: note the addresses of this network and get a token through a real
connection between two containers.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge reseau-bridge-par-defaut
```

Connect again to work:

```bash
dsoxlab run reseau-bridge-par-defaut
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check reseau-bridge-par-defaut
```
