# Cut a container off the network

A container reaches the outside by default. You will take this away without stopping or recreating it, on practice containers.

Related page: [Isolating a container from the network: none or an internal network](https://www.stephane-robert.info/en/docs/docker/isolate-a-container-from-the-network/).

## 🔧 Before you start

```bash
dsoxlab run reseau-interne
```

The lab prepares five containers: `dehors`, `trieur`, `stock`, `calcul` and `guichet`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🌍 1. By default a container gets out

```bash
docker run -d --name essai-un alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-un ip route
```

```text
242d99fa3091...
default via 172.17.0.1 dev eth0
172.17.0.0/16 dev eth0 scope link  src 172.17.0.2
```

The `default via` line is the **default route**: the way to everything outside the container network.

```bash
docker exec essai-un ping -c 1 1.1.1.1
```

```text
PING 1.1.1.1 (1.1.1.1): 56 data bytes
64 bytes from 1.1.1.1: seq=0 ttl=54 time=11.517 ms

--- 1.1.1.1 ping statistics ---
1 packets transmitted, 1 packets received, 0% packet loss
round-trip min/avg/max = 11.517/11.517/11.517 ms
```

`1.1.1.1` is a public address: the container gets out.

## ✂️ 2. Unplug a running container

```bash
docker network disconnect bridge essai-un
docker exec essai-un ls /sys/class/net
```

```text
lo
```

`bridge` is the default network. The `/sys/class/net` folder lists the network cards: only `lo`, the internal loop of the container, is left.

```bash
docker exec essai-un ping -c 1 1.1.1.1
```

```text
PING 1.1.1.1 (1.1.1.1): 56 data bytes
ping: sendto: Network unreachable
```

No way out anymore. The container is still running.

## 🏝️ 3. Create an internal network

```bash
docker network create --internal essai-clos
docker network connect essai-clos essai-un
docker exec essai-un ip route
```

```text
387a34bf6d87...
172.19.0.0/16 dev eth0 scope link  src 172.19.0.2
```

`--internal` creates a network **without a default route**. Its members talk to each other and cannot get out.

## 🗣️ 4. Call each other by name

```bash
docker run -d --name essai-deux --network essai-clos nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-un wget -q -S -O /dev/null http://essai-deux
```

```text
  HTTP/1.1 200 OK
  Server: nginx/1.30.5
```

On a network you create, a container finds the others by name. The default network does not.

## 🔀 5. One container on two networks

```bash
docker network connect bridge essai-un
docker exec essai-un ip route
```

```text
default via 172.17.0.1 dev eth1
172.17.0.0/16 dev eth1 scope link  src 172.17.0.2
172.19.0.0/16 dev eth0 scope link  src 172.19.0.2
```

`essai-un` now has one foot in each network: the default route is back, through `bridge`.

```bash
docker exec essai-un ping -c 1 1.1.1.1
docker exec essai-deux ls /sys/class/net
```

```text
PING 1.1.1.1 (1.1.1.1): 56 data bytes
64 bytes from 1.1.1.1: seq=0 ttl=54 time=11.294 ms

--- 1.1.1.1 ping statistics ---
1 packets transmitted, 1 packets received, 0% packet loss
round-trip min/avg/max = 11.294/11.294/11.294 ms
eth0
lo
```

`essai-un` gets out again. `essai-deux`, on the internal network only, has a single card besides `lo`, and no way out.

## 🚫 6. No network from the start

```bash
docker run --rm --network none alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /sys/class/net
```

```text
lo
```

`none` gives a container with `lo` only. For a running container, `docker network disconnect` has the same effect.

## 🧹 Clean up

```bash
docker rm -f essai-un essai-deux
docker network rm essai-clos
```

The practice containers and network are gone.

## 🎯 The challenge

Your turn: isolate running containers without recreating any.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge reseau-interne
```

Connect again to work:

```bash
dsoxlab run reseau-interne
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check reseau-interne
```
