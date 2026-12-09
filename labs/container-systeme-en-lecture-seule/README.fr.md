# Figer le système de fichiers d'un conteneur

Si un programme est piraté, il ne peut rien installer sur un système en **lecture seule**. On ouvre en écriture seulement les dossiers dont il a besoin.

Page associée : [Racine en lecture seule, et arrêt sans perte](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/racine-en-lecture-seule/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-systeme-en-lecture-seule
```

Le lab prépare un service dans `/opt/dsoxlab-container-systeme-en-lecture-seule`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## ✍️ 1. Un conteneur normal écrit partout

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /essai && echo ecrit'
```

```text
ecrit
```

## 🔒 2. Avec --read-only

```bash
docker run --rm --read-only alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /essai'
```

```text
sh: can't create /essai: Read-only file system
```

`Read-only file system`.

## 🧰 3. Ouvrir un seul dossier

```bash
docker run --rm --read-only --tmpfs /run:size=4m,noexec,nosuid alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo x > /run/f && echo ecrit && mount | grep " /run "'
```

```text
ecrit
tmpfs on /run type tmpfs (rw,nosuid,nodev,noexec,relatime,size=4096k,mode=755,inode64)
```

`--tmpfs` crée un dossier en mémoire. `size` fixe son plafond, `noexec` interdit d'y lancer un programme, `nosuid` ignore les droits setuid.

## 📐 4. Le plafond joue

```bash
docker run --rm --read-only --tmpfs /run:size=1m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a dd if=/dev/zero of=/run/gros bs=1M count=2
```

```text
dd: error writing '/run/gros': No space left on device
2+0 records in
1+0 records out
1048576 bytes (1.0MB) copied, 0.000682 seconds, 1.4GB/s
```

L'écriture s'arrête au plafond : `No space left on device`.

## 📝 5. Dans un fichier Compose

```bash
mkdir essai-fige
cd essai-fige
```

Tout se passe dans un dossier d'essai.

`read_only: true` fige la racine, `tmpfs` ouvre `/run`.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'while :; do date > /run/pouls; sleep 1; done'
    read_only: true
    tmpfs:
      - /run:size=4m,noexec,nosuid
```

```bash
docker compose up -d
sleep 2
docker compose exec worker cat /run/pouls
docker compose exec worker touch /interdit
```

```text
Wed Dec  9 04:48:57 UTC 2026
touch: /interdit: Read-only file system
```

Le service écrit son pouls dans `/run` ; tout autre endroit est refusé.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-fige
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service dont toute la racine est modifiable alors qu'il n'écrit qu'en un seul endroit.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-systeme-en-lecture-seule
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-systeme-en-lecture-seule
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-systeme-en-lecture-seule
```
