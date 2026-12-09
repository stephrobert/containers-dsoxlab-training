# Fichiers ouverts et mémoire partagée

Deux limites se règlent à la création du conteneur : le nombre de fichiers ouverts et la taille de `/dev/shm`.

Page associée : [Brider un conteneur : processeur, ulimits et mémoire partagée](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/brider-un-conteneur/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-ulimits-et-shm
```

Le lab prépare l'image `lab-ulimits:1.0`, qui sert au challenge.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📂 1. La limite de fichiers ouverts

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n'
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -Hn'
```

```text
1024
524288
```

La première valeur est la limite **souple**, celle qui s'applique. La seconde est la limite **dure**, le maximum que le programme peut s'accorder.

## ✏️ 2. La changer

```bash
docker run --rm --ulimit nofile=64:128 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n; ulimit -Hn'
```

```text
64
128
```

`--ulimit nofile=souple:dure`.

## 🧱 3. Atteindre la limite

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n 4; exec 3>/tmp/a; echo un; exec 4>/tmp/b; echo deux'
```

```text
un
sh: can't create /tmp/b: No file descriptors available
```

Le programme essaie d'ouvrir plus de fichiers que permis. Ce message signale un manque de descripteurs, pas un disque plein.

## 🧠 4. La mémoire partagée par défaut

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a df -h /dev/shm
```

```text
Filesystem                Size      Used Available Use% Mounted on
shm                      64.0M         0     64.0M   0% /dev/shm
```

`/dev/shm` ressemble à un disque, mais c'est de la mémoire. Sa taille par défaut est petite.

## 💥 5. La remplir

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a dd if=/dev/zero of=/dev/shm/essai bs=1M count=100
```

```text
dd: error writing '/dev/shm/essai': No space left on device
65+0 records in
64+0 records out
67108864 bytes (64.0MB) copied, 0.017185 seconds, 3.6GB/s
```

L'écriture s'arrête à la taille de `/dev/shm`.

## 📏 6. L'agrandir

```bash
docker run --rm --shm-size 128m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'df -h /dev/shm; dd if=/dev/zero of=/dev/shm/essai bs=1M count=100'
```

```text
Filesystem                Size      Used Available Use% Mounted on
shm                     128.0M         0    128.0M   0% /dev/shm
100+0 records in
100+0 records out
104857600 bytes (100.0MB) copied, 0.025658 seconds, 3.8GB/s
```

`--shm-size` règle la taille. Ce qui est écrit là compte dans la mémoire du conteneur : pensez-y en posant `--memory`.

## 🧹 Nettoyage

```bash
docker ps --filter name=essai-
```

Rien à supprimer : `--rm` a retiré chaque conteneur à sa sortie.

## 🎯 Le challenge

À vous : relever les valeurs par défaut, puis lancer des conteneurs bien réglés.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-ulimits-et-shm
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-ulimits-et-shm
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-ulimits-et-shm
```
