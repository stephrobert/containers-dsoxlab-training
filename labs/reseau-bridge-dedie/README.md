# Your own network: names and isolation

Creating a network gives you two things: containers call each other by name, and
outsiders cannot reach them.

Related page (French): [Default network or your own?](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Before you start

```bash
dsoxlab run reseau-bridge-dedie
```

You are connected to `docker.lab`. During the course, leave `avant`, `arriere` and `tiers` alone: that is for the challenge.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## ▶️ Two containers

```bash
docker run -d --name essai-web nginx:1.30-alpine
docker run -d --name essai-poste alpine:3.24 sleep 600
```

## 🛠️ 1. Create your network

`--subnet` picks the address range so it clashes with nothing else.

```bash
docker network create --subnet 172.30.9.0/24 essai-reseau
```

## 🔌 2. Connect the containers

```bash
docker network connect essai-reseau essai-web
docker network connect essai-reseau essai-poste
```

## 📞 3. Call by name

```bash
docker exec essai-poste wget -q -O /page.html http://essai-web
```

No error: on your own network, Docker turns names into addresses.

```bash
docker exec essai-poste nslookup essai-web
```

```text
Server:    127.0.0.11
...
Name:      essai-web
Address:   172.30.9.2
```

`127.0.0.11` is Docker's name server.

## ✂️ 4. Leave the default network

Joining a network does not leave the other one: `essai-web` is on both.

```bash
docker network disconnect bridge essai-web
```

A container on the default network can no longer reach it. Replace `172.17.0.2` with the
former address of your server. `-T 3` limits the wait to 3 seconds.

```bash
docker run --rm alpine:3.24 wget -q -T 3 -O /dev/null http://172.17.0.2
```

```text
wget: can't connect to remote host (172.17.0.2): Connection refused
```

## 🧹 Cleanup

A network in use cannot be removed. Remove the containers first.

```bash
docker rm -f essai-web essai-poste
docker network rm essai-reseau
docker rmi alpine:3.24 nginx:1.30-alpine
```

## 🎯 The challenge

Your turn: put two containers on their own network and keep a third one out.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge reseau-bridge-dedie
```

Connect again to work:

```bash
dsoxlab run reseau-bridge-dedie
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check reseau-bridge-dedie
```
