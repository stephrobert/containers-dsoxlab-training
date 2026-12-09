# Trois refus d'accès différents

« Problème de droits » recouvre plusieurs causes. Le message exact les distingue.

Page associée : [Droits sur un volume Docker : trois causes courantes d'un accès refusé](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/droits-sur-un-volume/).

## 🔧 Avant de commencer

```bash
dsoxlab run troubleshoot-permission-refusee
```

Le lab prépare les conteneurs `perm-a`, `perm-b`, `perm-c` et un témoin. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🚧 1. Le montage en lecture seule

```bash
mkdir essai-partage
docker run --rm -v "$PWD/essai-partage:/ref:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /ref/f
```

```text
touch: /ref/f: Read-only file system
```

`Read-only file system` : c'est le montage qui refuse. Aucun `chmod` n'y changera rien.

## 👤 2. Les droits du dossier

```bash
docker run --rm --user 3001 -v "$PWD/essai-partage:/donnees" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /donnees/f
```

```text
touch: /donnees/f: Permission denied
```

`Permission denied` : le montage autorise l'écriture, ce sont les droits qui refusent.

```bash
ls -ldn essai-partage
```

```text
drwxrwxr-x 2 1001 1001 4096 Dec  8 23:07 essai-partage
```

Le troisième champ est le numéro du propriétaire : ce n'est pas 3001.

```bash
sudo chown 3001 essai-partage
docker run --rm --user 3001 -v "$PWD/essai-partage:/donnees" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /donnees/f
ls -ln essai-partage
```

```text
total 0
-rw-r--r-- 1 3001 0 0 Dec  8 23:07 f
```

Donner le dossier à l'utilisateur du conteneur suffit, sans ouvrir à tout le monde.

## 🔍 3. Distinguer les deux dans la fiche

```bash
docker run -d --name essai-montage -v "$PWD/essai-partage:/ref:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-montage
```

```text
                "Destination": "/ref",
                "Mode": "ro",
                "RW": false,
```

Dans `Mounts`, la ligne `RW` dit si le montage autorise l'écriture.

## ⛔ 4. Un programme non exécutable

Créez ce petit script.

```bash
nano essai-script.sh
```

```sh
#!/bin/sh
echo salut
```

```bash
docker run --rm -v "$PWD/essai-script.sh:/script.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "/script.sh": permission denied

Run 'docker run --help' for more information
```

Ici le conteneur ne démarre même pas : c'est le droit d'exécution qui manque.

```bash
chmod +x essai-script.sh
docker run --rm -v "$PWD/essai-script.sh:/script.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
salut
```

## 🧹 Nettoyage

```bash
docker rm -f essai-montage
sudo rm -r essai-partage
rm essai-script.sh
```

Le conteneur et les fichiers d'essai ont disparu.

## 🎯 Le challenge

À vous : trois conteneurs butent sur un refus, pour trois causes.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge troubleshoot-permission-refusee
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run troubleshoot-permission-refusee
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check troubleshoot-permission-refusee
```
