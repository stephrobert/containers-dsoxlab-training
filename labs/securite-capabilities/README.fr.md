# Retirer les pouvoirs inutiles d'un conteneur

Root dans un conteneur n'a pas tous les pouvoirs : Docker lui en laisse un petit nombre, les **capabilities**. On peut en retirer, et en rendre une seule si besoin.

Page associée : [Durcir le runtime : capabilities et privilèges](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/securite/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-capabilities
```

Le lab prépare un service dans `/opt/dsoxlab-securite-capabilities`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔎 1. Lire ses pouvoirs

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep CapEff /proc/1/status
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep CapEff /proc/1/status
```

```text
CapEff:	00000000a80425fb
CapEff:	0000000000000000
```

`CapEff` est la liste des pouvoirs actifs, écrite en nombre. Avec `--cap-drop ALL`, tout est à zéro.

## 🚫 2. Un geste refusé

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
```

```text
reussi
chown: /f: Operation not permitted
```

Changer le propriétaire d'un fichier demande le pouvoir `CHOWN`. Sans lui : `Operation not permitted`.

## ➕ 3. Rendre exactement celui-là

```bash
docker run --rm --cap-drop ALL --cap-add CHOWN alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'touch /f && chown 5 /f && echo reussi'
```

```text
reussi
```

Les noms s'écrivent en majuscules, sans `CAP_`. Pour trouver le bon, lancez le geste qui échoue et cherchez quel pouvoir il demande dans `man 7 capabilities`.

## 🔁 4. Un autre exemple : changer de compte

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a su -s /bin/sh nobody -c id
docker run --rm --cap-drop ALL alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a su -s /bin/sh nobody -c id
```

```text
uid=65534(nobody) gid=65534(nobody) groups=65534(nobody)
su: can't set groups: Operation not permitted
```

`su` demande deux pouvoirs, `SETUID` et `SETGID`.

## 📝 5. Dans un fichier Compose

```bash
mkdir essai-pouvoirs
cd essai-pouvoirs
```

Tout se passe dans un dossier d'essai.

`cap_drop` retire, `cap_add` rend. Dans cet ordre.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    cap_drop:
      - ALL
    cap_add:
      - CHOWN
```

```bash
docker compose up -d
sleep 1
docker compose exec worker grep CapEff /proc/1/status
```

```text
CapEff:	0000000000000001
```

Un seul pouvoir reste : le premier (`CHOWN` vaut 1).

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-pouvoirs
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service qui s'arrête dès qu'on lui retire tous ses pouvoirs. Lequel lui faut-il ?

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-capabilities
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-capabilities
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-capabilities
```
