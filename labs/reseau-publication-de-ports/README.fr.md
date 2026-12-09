# Publier un port, et seulement où il faut

`-p 8101:80` ouvre un port sur toutes les adresses de la machine. Ce cours vous montre comment choisir qui peut entrer, sur des conteneurs d'essai.

Page associée : [Publier un port Docker sans exposer tout l'hôte](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/).

## 🔧 Avant de commencer

```bash
dsoxlab run reseau-publication-de-ports
```

Le lab prépare trois conteneurs, `vitrine`, `annexe` et `interne`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🌍 1. Publier sans préciser d'adresse

```bash
docker run -d --name essai-partout -p 8101:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-partout
```

```text
24d25dc5b99d...
80/tcp -> 0.0.0.0:8101
80/tcp -> [::]:8101
```

`0.0.0.0` veut dire « toutes les adresses IPv4 de la machine », et `[::]` toutes les adresses IPv6. N'importe qui sur le réseau peut entrer.

## 🏠 2. Réserver le port à la machine

```bash
docker run -d --name essai-local -p 127.0.0.1:8102:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-local
```

```text
03061fcf1bab...
80/tcp -> 127.0.0.1:8102
```

L'adresse se place devant : `adresse:port-de-la-machine:port-du-conteneur`. `127.0.0.1` ne désigne que la machine elle-même.

## 🔎 3. Vérifier de l'extérieur

```bash
ip -4 -brief address show
```

```text
lo               UNKNOWN        127.0.0.1/8
enp1s0           UP             10.10.120.11/24 metric 100
```

Repérez l'adresse de la carte réseau, ici `10.10.120.11`. C'est par elle que les autres machines arrivent. Remplacez-la par la vôtre dans la suite.

```bash
curl -sI http://10.10.120.11:8101
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
```

Le premier conteneur répond.

```bash
curl -sS http://10.10.120.11:8102
```

```text
curl: (7) Failed to connect to 10.10.120.11 port 8102 after 0 ms: Could not connect to server
```

Le second refuse : son port n'existe que sur `127.0.0.1`.

```bash
curl -sI http://127.0.0.1:8102
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.5
```

## 🎯 4. N'ouvrir que sur l'adresse réseau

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

C'est l'inverse : ce port répond par le réseau, et plus par `127.0.0.1`.

## 🔒 5. Ne rien publier du tout

```bash
docker run -d --name essai-ferme nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-ferme
```

```text
cab039162df2...
```

`docker port` n'affiche rien : aucun port n'est publié.

```bash
docker inspect essai-ferme
```

```text
                    "IPAddress": "172.17.0.5",
```

Relevez l'adresse du conteneur à la ligne `IPAddress`. Un autre conteneur du même réseau le joint par cette adresse, sans publication.

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a wget -S -q -O /dev/null http://172.17.0.5
```

```text
  HTTP/1.1 200 OK
  Server: nginx/1.30.5
```

Utilisez l'adresse que vous venez de lire. `wget` obtient une réponse : le service marche, et reste invisible depuis le réseau.

## ♻️ 6. Changer la publication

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

La publication se décide à la création. Pour la changer, on supprime le conteneur et on le recrée sous le même nom.

## 🧹 Nettoyage

```bash
docker rm -f essai-partout essai-local essai-reseau essai-ferme
docker ps --filter name=essai-
```

La liste est vide : seuls les conteneurs du challenge restent.

## 🎯 Le challenge

À vous : trois conteneurs sont mal publiés.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge reseau-publication-de-ports
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run reseau-publication-de-ports
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check reseau-publication-de-ports
```
