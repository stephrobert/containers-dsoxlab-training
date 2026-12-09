# Un réseau à soi : nommer et isoler

En créant un réseau, vous obtenez deux choses : les conteneurs s'appellent par leur
nom, et les autres ne les atteignent plus.

Page associée : [Réseau par défaut ou réseau à soi ?](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Avant de commencer

```bash
dsoxlab run reseau-bridge-dedie
```

Vous êtes connecté à `docker.lab`. Pendant le cours, ne touchez pas à `avant`, `arriere` et `tiers` : c'est pour le challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## ▶️ Deux conteneurs

```bash
docker run -d --name essai-web nginx:1.30-alpine
docker run -d --name essai-poste alpine:3.24 sleep 600
```

## 🛠️ 1. Créer votre réseau

`--subnet` choisit la plage d'adresses, pour qu'elle ne gêne aucun autre réseau.

```bash
docker network create --subnet 172.30.9.0/24 essai-reseau
```

## 🔌 2. Y brancher les conteneurs

```bash
docker network connect essai-reseau essai-web
docker network connect essai-reseau essai-poste
```

## 📞 3. Appeler par le nom

```bash
docker exec essai-poste wget -q -O /page.html http://essai-web
```

Aucune erreur : sur un réseau créé par vous, Docker traduit les noms en adresses.

```bash
docker exec essai-poste nslookup essai-web
```

```text
Server:    127.0.0.11
...
Name:      essai-web
Address:   172.30.9.2
```

`127.0.0.11` est le serveur de noms de Docker.

## ✂️ 4. Débrancher du réseau par défaut

Se brancher à un réseau ne débranche pas de l'autre : `essai-web` est sur les deux.

```bash
docker network disconnect bridge essai-web
```

Un conteneur resté sur le réseau par défaut ne l'atteint plus. Mettez à la place de
`172.17.0.2` l'ancienne adresse de votre serveur. `-T 3` limite l'attente à 3 secondes.

```bash
docker run --rm alpine:3.24 wget -q -T 3 -O /dev/null http://172.17.0.2
```

```text
wget: can't connect to remote host (172.17.0.2): Connection refused
```

## 🧹 Nettoyage

Un réseau encore utilisé ne se supprime pas. Retirez d'abord les conteneurs.

```bash
docker rm -f essai-web essai-poste
docker network rm essai-reseau
docker rmi alpine:3.24 nginx:1.30-alpine
```

## 🎯 Le challenge

À vous : placer deux conteneurs sur un réseau à eux, et en écarter un troisième.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge reseau-bridge-dedie
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run reseau-bridge-dedie
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check reseau-bridge-dedie
```
