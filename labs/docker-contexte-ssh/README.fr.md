# Piloter un autre moteur avec un contexte

Un **contexte** dit à la commande `docker` à quel moteur parler : celui de la machine, ou un autre à travers SSH.

Page associée : [Administrer le démon et ses contextes](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/daemon-config/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-contexte-ssh
```

Le lab prépare un accès SSH nommé `dsoxlab-ssh-target` vers une seconde machine. Il sert au challenge.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📋 1. Voir les contextes

```bash
docker context ls
```

```text
NAME        DESCRIPTION                               DOCKER ENDPOINT               ERROR
default *   Current DOCKER_HOST based configuration   unix:///var/run/docker.sock
```

L'étoile marque le contexte utilisé.

## ➕ 2. En créer un

```bash
docker context create essai-local --docker host=unix:///run/docker.sock
docker context create essai-loin --docker host=ssh://essai-inconnu
docker context ls
```

```text
essai-local
Successfully created context "essai-local"
essai-loin
Successfully created context "essai-loin"
NAME          DESCRIPTION                               DOCKER ENDPOINT               ERROR
default *     Current DOCKER_HOST based configuration   unix:///var/run/docker.sock
essai-local                                             unix:///run/docker.sock
essai-loin                                              ssh://essai-inconnu
```

`unix://` vise un moteur de la machine, `ssh://nom` un moteur distant. `nom` peut être un alias de `~/.ssh/config`. Créer un contexte ne teste rien.

## 🎯 3. L'utiliser pour une seule commande

```bash
docker --context essai-local ps
docker context show
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
default
```

`--context` ne change pas le contexte sélectionné.

## ❌ 4. Un contexte qui ne répond pas

```bash
docker --context essai-loin ps
```

```text
error during connect: Get "http://docker.example.com/v1.56/containers/json": command [ssh -o ConnectTimeout=30 -T -- essai-inconnu docker system dial-stdio] has exited with exit status 255, make sure the URL is valid, and Docker 18.09 or later is installed on the remote host: stderr=ssh: Could not resolve hostname essai-inconnu: Name or service not known
```

L'erreur vient de SSH : testez d'abord `ssh nom`.

## 🔀 5. Sélectionner, puis revenir

```bash
docker context use essai-local
docker context show
docker context use default
```

```text
essai-local
Current context is now "essai-local"
essai-local
default
Current context is now "default"
```

`use` change le contexte pour toutes les commandes suivantes. Revenez à `default` ensuite.

## 🪪 6. Savoir quel moteur répond

```bash
docker --context essai-local info
```

```text
 Server Version: 29.9.2
 Name: docker.lab
 ID: 36d65223-a530-4bd0-9da2-556179fb0080
```

`Name` est le nom de la machine qui répond : la preuve que vous parlez au bon moteur.

## 🧹 Nettoyage

```bash
docker context rm essai-local essai-loin
docker context show
```

Les contextes d'essai ont disparu et `default` est sélectionné.

## 🎯 Le challenge

À vous : piloter le moteur de la seconde machine sans changer de contexte courant.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-contexte-ssh
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-contexte-ssh
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-contexte-ssh
```
