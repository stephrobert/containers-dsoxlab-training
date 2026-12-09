# De quoi un conteneur est-il isolé ?

Un conteneur est un processus ordinaire qui voit une partie de la machine. Vous allez regarder les cloisons une par une, sur un conteneur d'essai.

Page associée : [Namespaces et cgroups : mesurer l'isolation d'un conteneur](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/sous-le-capot/).

## 🔧 Avant de commencer

```bash
dsoxlab run internes-namespaces
```

Le lab prépare le conteneur `cloisonne`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 👀 1. Ce que le conteneur voit

```bash
docker run -d --name essai-cloison alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 4321
docker exec essai-cloison ps
```

```text
7227b8f1e891...
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 4321
    7 root      0:00 ps
```

Dans le conteneur, `sleep` a le PID 1 et il n'y a presque rien d'autre. Un PID est le numéro d'un processus.

## 🔭 2. Ce que la machine voit

```bash
ps -ef | grep 'sleep 4321' | grep -v grep
```

```text
root        9287    9260 18 23:05 ?        00:00:00 sleep 4321
```

Le même processus existe sur la machine, avec un autre numéro (la deuxième colonne). L'isolation ne joue que dans un sens.

```bash
docker top essai-cloison
```

```text
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                9287                9260                15                  23:05               ?                   00:00:00            sleep 4321
```

`docker top` donne ce numéro directement, dans la colonne `PID`.

## 🧱 3. Lire les cloisons

```bash
sudo ls -l /proc/$(pgrep -f 'sleep 4321')/ns
```

```text
lrwxrwxrwx 1 root root 0 Dec  8 23:05 net -> net:[4026532372]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 pid -> pid:[4026532370]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 uts -> uts:[4026532367]
```

Chaque cloison s'appelle un **namespace**. Le numéro entre crochets l'identifie. `$(pgrep -f ...)` retrouve le PID à votre place.

```bash
sudo ls -l /proc/1/ns
```

```text
lrwxrwxrwx 1 root root 0 Dec  8 23:05 net -> net:[4026531840]
lrwxrwxrwx 1 root root 0 Dec  8 23:03 pid -> pid:[4026531836]
lrwxrwxrwx 1 root root 0 Dec  8 23:05 uts -> uts:[4026531838]
```

Ce sont celles du premier processus de la machine. Pour `net`, `pid` et `uts`, les numéros diffèrent : le conteneur a les siennes.

## 🏷️ 4. Son propre nom de machine

```bash
hostname
docker exec essai-cloison hostname
```

```text
docker.lab
7227b8f1e891
```

C'est la cloison `uts` : le conteneur porte son identifiant comme nom de machine.

## 🌐 5. Retirer une cloison

```bash
docker run --rm --network host alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a hostname
docker run --rm --network host alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /sys/class/net
```

```text
docker.lab
br-e3f96b725201
docker0
enp1s0
lo
veth277f223
```

`--network host` supprime la cloison réseau : le conteneur voit les cartes réseau de la machine. Chaque cloison retirée donne un accès de plus.

## 👤 6. Qui est root ?

```bash
docker exec essai-cloison id -u
ps -o user= -p $(pgrep -f 'sleep 4321')
```

```text
0
root
```

`0` dans le conteneur, et `root` sur la machine : par défaut, c'est le même utilisateur. D'où l'intérêt de ne pas lancer ses services en root.

## 🧹 Nettoyage

```bash
docker rm -f essai-cloison
```

Le conteneur d'essai a disparu.

## 🎯 Le challenge

À vous : dire précisément de quoi un conteneur est isolé, et de quoi il ne l'est pas.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge internes-namespaces
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run internes-namespaces
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check internes-namespaces
```
