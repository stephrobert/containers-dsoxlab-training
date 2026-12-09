# Retrouver un volume sans tout nettoyer

Un **volume orphelin** n'est attaché à aucun conteneur, mais ses données existent encore. On le repère par ses étiquettes, et on ne supprime que ce qui est certain.

Page associée : [Retrouver des données orphelines sans tout effacer](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/donnees-orphelines/).

## 🔧 Avant de commencer

```bash
dsoxlab run donnees-volume-orphelin
```

Le lab prépare un service dans `/opt/dsoxlab-donnees-volume-orphelin`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧰 1. Deux volumes avec des étiquettes

```bash
docker volume create --label equipe=essai essai-utile
docker volume create --label equipe=essai essai-vide
docker run --rm -v essai-utile:/d alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo recu-important > /d/recu.txt'
```

```text
essai-utile
essai-vide
```

`--label` colle une étiquette `nom=valeur` sur le volume.

## 🔎 2. Repérer les orphelins

```bash
docker volume ls --filter dangling=true --filter label=equipe=essai
```

```text
DRIVER    VOLUME NAME
local     essai-utile
local     essai-vide
```

`dangling` : aucun conteneur ne l'utilise. `--filter label=` ne garde que les volumes étiquetés `equipe=essai`.

## 📋 3. Vérifier avant d'agir

```bash
docker volume inspect essai-vide
```

```text
            "equipe": "essai"
        "Mountpoint": "/var/lib/docker/volumes/essai-vide/_data",
        "Name": "essai-vide",
```

Lisez `Labels` : c'est la preuve que ce volume est bien celui que vous croyez.

## 👀 4. Lire sans modifier

```bash
docker run --rm -v essai-utile:/data:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /data/recu.txt
```

```text
recu-important
```

`:ro` : on lit, on ne touche pas.

## 🗑️ 5. Supprimer un seul volume, par son nom

```bash
docker volume rm essai-vide
docker volume ls --filter label=equipe=essai
```

```text
essai-vide
DRIVER    VOLUME NAME
local     essai-utile
```

`docker volume prune` supprimerait **tous** les volumes orphelins, dont ceux d'autres équipes. Nommez toujours le volume à retirer.

## 🧹 Nettoyage

```bash
docker volume rm essai-utile
```

Les volumes d'essai ont disparu.

## 🎯 Le challenge

À vous : rattacher un volume orphelin à son service, et supprimer l'autre, sans rien d'autre.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge donnees-volume-orphelin
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run donnees-volume-orphelin
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check donnees-volume-orphelin
```
