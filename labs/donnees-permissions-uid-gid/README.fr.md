# Pourquoi un conteneur ne peut pas écrire

Un `Permission denied` sur un dossier partagé vient presque toujours des numéros d'utilisateur et de groupe. Vous allez les lire et les corriger, sur un dossier d'essai.

Page associée : [Droits sur un volume Docker : trois causes courantes d'un accès refusé](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/droits-sur-un-volume/).

## 🔧 Avant de commencer

```bash
dsoxlab run donnees-permissions-uid-gid
```

Le lab prépare `/srv/echanges` et les conteneurs `collecte`, `controle` et `visiteur`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🪪 1. Qui est le conteneur ?

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
docker run --rm --user 3001:3500 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
```

```text
uid=0(root) gid=0(root) groups=0(root),0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
uid=3001 gid=3500 groups=3500
```

Linux ne connaît que des numéros : `uid` pour l'utilisateur, `gid` pour le groupe. Sans `--user`, ce conteneur est root (`0`).

## ⛔ 2. L'accès refusé

```bash
sudo mkdir /srv/essai-depot
ls -ld /srv/essai-depot
```

```text
drwxr-xr-x 2 root root 4096 Dec  8 23:03 /srv/essai-depot
```

Le dossier appartient à `root`, et seul lui peut y écrire (`drwxr-xr-x`).

```bash
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/un
```

```text
touch: /depot/un: Permission denied
```

Le montage ne change pas les droits : l'utilisateur 3001 n'est ni propriétaire ni root.

## 👥 3. Donner l'écriture à un groupe

```bash
sudo chgrp 3500 /srv/essai-depot
sudo chmod 775 /srv/essai-depot
ls -ld /srv/essai-depot
```

```text
drwxrwxr-x 2 root 3500 4096 Dec  8 23:03 /srv/essai-depot
```

`chgrp` change le groupe du dossier, `775` donne l'écriture à ce groupe, et à lui seul en plus du propriétaire.

```bash
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/un
ls -ln /srv/essai-depot
```

```text
total 0
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

## ➕ 4. Un groupe supplémentaire

```bash
docker run --rm --user 3002:3002 --group-add 3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/deux
ls -ln /srv/essai-depot
```

```text
total 0
-rw-r--r-- 1 3002 3002 0 Dec  8 23:03 deux
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

`--group-add` ajoute un groupe au conteneur : il peut écrire. Mais `deux` appartient au groupe `3002`, le groupe principal de son auteur.

## 🧲 5. Faire hériter le groupe du dossier

```bash
sudo chmod 2775 /srv/essai-depot
ls -ld /srv/essai-depot
docker run --rm --user 3002:3002 --group-add 3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/trois
ls -ln /srv/essai-depot
```

```text
drwxrwsr-x 2 root 3500 4096 Dec  8 23:03 /srv/essai-depot
total 0
-rw-r--r-- 1 3002 3002 0 Dec  8 23:03 deux
-rw-r--r-- 1 3002 3500 0 Dec  8 23:03 trois
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

Le `2` devant ajoute le **setgid** (le `s` dans les droits) : tout nouveau fichier prend le groupe du dossier. `deux`, créé avant, ne change pas.

## 📝 6. Un fichier qui existe déjà

```bash
echo debut | sudo tee /srv/essai-depot/journal
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo suite >> /depot/journal'
```

```text
debut
sh: can't create /depot/journal: Permission denied
```

Les droits du dossier ne s'appliquent pas aux fichiers déjà là : celui-ci appartient à `root` et reste fermé.

```bash
sudo chgrp 3500 /srv/essai-depot/journal
sudo chmod 664 /srv/essai-depot/journal
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo suite >> /depot/journal'
cat /srv/essai-depot/journal
```

```text
debut
suite
```

On corrige le fichier lui-même. Évitez `chmod 777` : il ouvre le dossier à tout le monde.

## 🧹 Nettoyage

```bash
sudo rm -r /srv/essai-depot
```

Le dossier d'essai a disparu.

## 🎯 Le challenge

À vous : deux services doivent écrire dans un dossier commun, sans être recréés.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge donnees-permissions-uid-gid
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run donnees-permissions-uid-gid
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check donnees-permissions-uid-gid
```
