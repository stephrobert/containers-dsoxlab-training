# Couper le réseau d'un conteneur

Un conteneur sort par défaut vers l'extérieur. Vous allez le lui retirer, sans l'arrêter ni le recréer, sur des conteneurs d'essai.

Page associée : [Isoler un conteneur du réseau : none ou réseau interne](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/reseau-interne/).

## 🔧 Avant de commencer

```bash
dsoxlab run reseau-interne
```

Le lab prépare cinq conteneurs : `dehors`, `trieur`, `stock`, `calcul` et `guichet`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🌍 1. Un conteneur sort par défaut

```bash
docker run -d --name essai-un alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 3600
docker exec essai-un ip route
```

```text
242d99fa3091...
default via 172.17.0.1 dev eth0
172.17.0.0/16 dev eth0 scope link  src 172.17.0.2
```

La ligne `default via` est la **route par défaut** : le chemin vers tout ce qui n'est pas sur le réseau du conteneur.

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

`1.1.1.1` est une adresse publique : le conteneur sort.

## ✂️ 2. Débrancher un conteneur qui tourne

```bash
docker network disconnect bridge essai-un
docker exec essai-un ls /sys/class/net
```

```text
lo
```

`bridge` est le réseau par défaut. Le dossier `/sys/class/net` liste les cartes réseau : il ne reste que `lo`, la boucle interne du conteneur.

```bash
docker exec essai-un ping -c 1 1.1.1.1
```

```text
PING 1.1.1.1 (1.1.1.1): 56 data bytes
ping: sendto: Network unreachable
```

Plus aucun chemin vers l'extérieur. Le conteneur, lui, tourne toujours.

## 🏝️ 3. Créer un réseau interne

```bash
docker network create --internal essai-clos
docker network connect essai-clos essai-un
docker exec essai-un ip route
```

```text
387a34bf6d87...
172.19.0.0/16 dev eth0 scope link  src 172.19.0.2
```

`--internal` crée un réseau **sans route par défaut**. Ses membres se parlent entre eux et ne sortent pas.

## 🗣️ 4. S'appeler par son nom

```bash
docker run -d --name essai-deux --network essai-clos nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker exec essai-un wget -q -S -O /dev/null http://essai-deux
```

```text
  HTTP/1.1 200 OK
  Server: nginx/1.30.5
```

Sur un réseau que vous créez, un conteneur retrouve les autres par leur nom. Le réseau par défaut ne le fait pas.

## 🔀 5. Un conteneur sur deux réseaux

```bash
docker network connect bridge essai-un
docker exec essai-un ip route
```

```text
default via 172.17.0.1 dev eth1
172.17.0.0/16 dev eth1 scope link  src 172.17.0.2
172.19.0.0/16 dev eth0 scope link  src 172.19.0.2
```

`essai-un` a maintenant un pied sur chaque réseau : la route par défaut est revenue, par `bridge`.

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

`essai-un` sort de nouveau. `essai-deux`, resté sur le seul réseau interne, n'a qu'une carte en plus de `lo`, et aucune sortie.

## 🚫 6. Aucun réseau dès le départ

```bash
docker run --rm --network none alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /sys/class/net
```

```text
lo
```

`none` donne un conteneur qui n'a que `lo`. Pour un conteneur déjà lancé, c'est `docker network disconnect` qui produit le même effet.

## 🧹 Nettoyage

```bash
docker rm -f essai-un essai-deux
docker network rm essai-clos
```

Les conteneurs et le réseau d'essai ont disparu.

## 🎯 Le challenge

À vous : isoler des conteneurs qui tournent, sans en recréer aucun.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge reseau-interne
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run reseau-interne
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check reseau-interne
```
