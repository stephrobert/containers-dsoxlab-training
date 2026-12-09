# Le réseau par défaut, et ce qu'il ne fait pas

Deux conteneurs lancés sans option peuvent se parler, mais pas n'importe comment.

Page associée : [Réseau par défaut ou réseau à soi ?](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/).

## 🔧 Avant de commencer

```bash
dsoxlab run reseau-bridge-par-defaut
```

Vous êtes connecté à `docker.lab`. Pendant le cours, ne touchez pas à `avant` et `arriere` : c'est pour le challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## ▶️ Deux conteneurs

Un serveur web, et un « poste » d'où vous l'appellerez.

```bash
docker run -d --name essai-web nginx:1.30-alpine
docker run -d --name essai-poste alpine:3.24 sleep 600
```

Sans option, ils vont sur le réseau par défaut, nommé `bridge`.

## 🏠 1. L'adresse du serveur

```bash
docker inspect essai-web --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

```text
172.17.0.2
```

## 🚪 2. La passerelle

La passerelle est la porte de sortie du réseau. On la demande au **réseau** :

```bash
docker network inspect bridge --format '{{(index .IPAM.Config 0).Gateway}}'
```

```text
172.17.0.1
```

`index ... 0` prend la première configuration d'adresses du réseau. Cette adresse
appartient à la machine elle-même, sur une interface créée par Docker :

```bash
ip -brief address show docker0
```

```text
docker0          UP             172.17.0.1/16 ...
```

## 📞 3. Appeler par l'adresse

Remplacez l'adresse par la vôtre. `wget` télécharge la page, `-O` choisit le fichier.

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

## ❌ 4. Appeler par le nom

```bash
docker exec essai-poste wget -q -O /page.html http://essai-web
```

```text
wget: bad address 'essai-web'
```

Sur le réseau par défaut, **les noms ne marchent pas**. Seules les adresses marchent, et
elles peuvent changer quand on recrée un conteneur. Le lab suivant règle ce problème.

## 🧹 Nettoyage

```bash
docker rm -f essai-web essai-poste
docker rmi alpine:3.24 nginx:1.30-alpine
```

## 🎯 Le challenge

À vous : relever les adresses de ce réseau et obtenir un jeton par une vraie
connexion entre deux conteneurs.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge reseau-bridge-par-defaut
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run reseau-bridge-par-defaut
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check reseau-bridge-par-defaut
```
