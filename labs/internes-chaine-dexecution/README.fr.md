# Qui lance vraiment un conteneur ?

`docker run` passe par plusieurs programmes. Vous allez les retrouver parmi les processus de la machine.

Page associée : [Qui lance un conteneur : la chaîne d'exécution de Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/chaine-d-execution/).

## 🔧 Avant de commencer

```bash
dsoxlab run internes-chaine-dexecution
```

Le lab prépare le conteneur `maillon`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧩 1. Les programmes en présence

```bash
docker version
```

```text
Server: Docker Engine - Community
 Engine:
  Version:          29.9.2
 containerd:
  Version:          v2.4.2
 runc:
  Version:          1.5.2
  Version:          0.19.0
```

La partie `Server` liste le moteur (`Engine`), puis `containerd` et `runc`.

```bash
ps -eo pid,ppid,comm | grep -E 'dockerd|containerd'
```

```text
    749       1 containerd
    761       1 dockerd
```

`dockerd` reçoit vos commandes. `containerd` gère les conteneurs. La colonne `PPID` donne le parent de chaque processus.

## ▶️ 2. Lancer un conteneur et le chercher

```bash
docker run -d --name essai-chaine alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 5432
docker top essai-chaine
```

```text
4df8fad96587...
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                10566               10540               12                  23:05               ?                   00:00:00            sleep 5432
```

`PID` est le numéro de `sleep` sur la machine, `PPID` celui de son parent.

## 👪 3. Remonter au parent

```bash
ps -o pid,ppid,comm -p $(ps -o ppid= -p $(pgrep -f 'sleep 5432'))
```

```text
    PID    PPID COMMAND
  10540       1 containerd-shim
```

Le parent est un `containerd-shim`. Chaque conteneur a le sien. `$( )` enchaîne deux recherches : le PID de `sleep`, puis celui de son parent.

```bash
ps -ef | grep 'containerd-shim' | grep -v grep
```

```text
root       10540       1  0 23:05 ?        00:00:00 /usr/bin/containerd-shim-runc-v2 -namespace moby -id 4df8fad96587... -address /run/containerd/containerd.sock
```

La ligne de commande de chaque shim contient l'identifiant de son conteneur, après `-id`.

## 👻 4. Et runc ?

```bash
pgrep -a runc
```

Rien : `runc` crée le conteneur puis s'arrête. Le shim reste à sa place.

## ➗ 5. Un shim par conteneur

```bash
docker run -d --name essai-chaine-bis alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 6543
pgrep -c -f containerd-shim
docker rm -f essai-chaine-bis
pgrep -c -f containerd-shim
```

```text
e72f5254d2b6...
2
essai-chaine-bis
1
```

`pgrep -c` compte. Le nombre de shims suit le nombre de conteneurs en marche.

## 🧹 Nettoyage

```bash
docker rm -f essai-chaine
```

Les conteneurs d'essai ont disparu.

## 🎯 Le challenge

À vous : retrouver la chaîne complète de deux conteneurs.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge internes-chaine-dexecution
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run internes-chaine-dexecution
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check internes-chaine-dexecution
```
