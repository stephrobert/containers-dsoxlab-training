# Publish a port, only where needed

`-p 8101:80` opens a port on every address of the machine. This course shows how to choose who can get in, on practice containers.

Related page: [Docker documentation](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/).

## 🔧 Before you start

```bash
dsoxlab run reseau-publication-de-ports
```

The lab prepares three containers, `vitrine`, `annexe` and `interne`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🌍 1. Publish without an address

```bash
docker run -d --name essai-partout -p 8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-partout
```

```text
24d25dc5b99d...
80/tcp -> 0.0.0.0:8101
80/tcp -> [::]:8101
```

`0.0.0.0` means every IPv4 address of the machine, and `[::]` every IPv6 address. Anyone on the network can get in.

## 🏠 2. Keep the port for this machine only

```bash
docker run -d --name essai-local -p 127.0.0.1:8102:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-local
```

```text
03061fcf1bab...
80/tcp -> 127.0.0.1:8102
```

The address goes first: `address:machine-port:container-port`. `127.0.0.1` means the machine itself only.

## 🔎 3. Check from the outside

```bash
ip -4 -brief address show
```

```text
lo               UNKNOWN        127.0.0.1/8
enp1s0           UP             10.10.120.11/24 metric 100
```

Find the address of the network card, here `10.10.120.11`. Other machines come in through it. Replace it with yours below.

```bash
curl -sI http://10.10.120.11:8101
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
```

The first container answers.

```bash
curl -sS http://10.10.120.11:8102
```

```text
curl: (7) Failed to connect to 10.10.120.11 port 8102 after 0 ms: Could not connect to server
```

The second one refuses: its port only exists on `127.0.0.1`.

```bash
curl -sI http://127.0.0.1:8102
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
```

## 🎯 4. Open on the network address only

```bash
docker run -d --name essai-reseau -p 10.10.120.11:8103:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-reseau
curl -sS http://127.0.0.1:8103
```

```text
46b47bd95777...
80/tcp -> 10.10.120.11:8103
curl: (7) Failed to connect to 127.0.0.1 port 8103 after 0 ms: Could not connect to server
```

The opposite: this port answers through the network, no longer through `127.0.0.1`.

## 🔒 5. Publish nothing at all

```bash
docker run -d --name essai-ferme nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-ferme
```

```text
cab039162df2...
```

`docker port` prints nothing: no port is published.

```bash
docker inspect essai-ferme
```

```text
                    "IPAddress": "172.17.0.5",
```

Read the container address on the `IPAddress` line. Another container of the same network reaches it through this address, without publishing.

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a wget -S -q -O /dev/null http://172.17.0.5
```

```text
  HTTP/1.1 200 OK
  Server: nginx/1.30.5
```

Use the address you have just read. `wget` gets an answer: the service works and stays invisible from the network.

## ♻️ 6. Change the publication

```bash
docker rm -f essai-partout
docker run -d --name essai-partout -p 127.0.0.1:8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-partout
```

```text
essai-partout
26cf59c67853...
80/tcp -> 127.0.0.1:8101
```

Publication is decided at creation. To change it, remove the container and create it again under the same name.

## 🧹 Clean up

```bash
docker rm -f essai-partout essai-local essai-reseau essai-ferme
docker ps --filter name=essai-
```

The list is empty: only the challenge containers remain.

## 🎯 The challenge

Your turn: three containers are badly published.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge reseau-publication-de-ports
```

Connect again to work:

```bash
dsoxlab run reseau-publication-de-ports
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check reseau-publication-de-ports
```
