# Retirer à un compte l'accès à Docker

Qui peut parler au démon peut devenir **root** sur la machine. Cet accès passe par le fichier `/run/docker.sock`.

Page associée : [Retirer les accès directs au moteur](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/retirer-les-acces-directs/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-groupe-docker
```

Le lab prépare un compte `dsoxlab-auditor`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 👤 1. Un compte d'essai dans le groupe docker

```bash
sudo useradd -m essai-un
sudo usermod -aG docker essai-un
id essai-un
```

```text
uid=1002(essai-un) gid=1002(essai-un) groups=1002(essai-un),989(docker)
```

`-aG` **ajoute** un groupe. Sans le `a`, tous les autres groupes seraient retirés.

## ⚠️ 2. Ce que cet accès permet

```bash
sudo -u essai-un docker run --rm -v /etc:/hote:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a head -n 1 /hote/shadow
```

```text
root:*:20787:0:99999:7:::
```

Sans aucun `sudo` à l'intérieur, ce compte lit le fichier des mots de passe de la machine.

## ➖ 3. Retirer le groupe

```bash
sudo gpasswd -d essai-un docker
sudo -u essai-un docker ps
```

```text
Removing user essai-un from group docker
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

`gpasswd -d` retire un seul groupe. Une session déjà ouverte garde ses anciens droits jusqu'à la déconnexion.

## 🚪 4. Une autre porte : l'ACL

```bash
sudo setfacl -m u:essai-un:rw /run/docker.sock
sudo -u essai-un docker ps
getfacl /run/docker.sock
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
getfacl: Removing leading '/' from absolute path names
# file: run/docker.sock
# owner: root
# group: docker
user::rw-
user:essai-un:rw-
group::rw-
mask::rw-
other::---
```

Une **ACL** est un droit donné à un compte précis sur un fichier. Le compte n'est plus dans le groupe, et il passe quand même.

## 🔒 5. Fermer aussi cette porte

```bash
sudo setfacl -x u:essai-un /run/docker.sock
sudo -u essai-un docker ps
```

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

## 🧹 Nettoyage

```bash
sudo userdel -r essai-un
ls -l /run/docker.sock
```

Le compte d'essai a disparu.

## 🎯 Le challenge

À vous : un compte dont la mission est finie peut encore joindre le démon.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-groupe-docker
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-groupe-docker
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-groupe-docker
```
