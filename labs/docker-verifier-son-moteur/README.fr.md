# Docker est installé, mais fonctionne-t-il ?

Docker a deux parties : le **client**, la commande `docker`, et le **démon**, le
programme qui fait le travail. Ce cours apprend à savoir laquelle répond.

Page associée : [Installer Docker et prouver qu'il fonctionne](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/installation/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-verifier-son-moteur
```

Vous êtes connecté à `docker.lab`. Sur cette machine, Docker est en panne **exprès** : c'est le challenge. Pendant le
cours, regardez-le sans le réparer.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## 🔍 1. Le client répond-il ?

```bash
docker --version
```

```text
Docker version 29.9.2, build a82e528
```

La commande est installée. Cela ne dit rien du démon.

## 📞 2. Le démon répond-il ?

```bash
docker version
```

Le bloc `Client` s'affiche toujours. Sous ce bloc, deux erreurs sont possibles :

```text
Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

La première veut dire que personne ne répond : regardez le **service**. La seconde,
que vous n'avez pas le droit de lui parler : regardez les **groupes**.

## ⚙️ 3. Lire l'état d'un service

`systemd` gère les services. Deux questions différentes :

```bash
systemctl is-active docker
systemctl is-enabled docker
```

`is-active` : tourne-t-il maintenant ? `is-enabled` : démarrera-t-il avec la machine ?
Notez les deux réponses.

## 🔁 4. Démarrer et activer, sur un autre service

Entraînez-vous sur `systemd-timesyncd`, qui règle l'heure de la machine.

```bash
sudo systemctl stop systemd-timesyncd
systemctl is-active systemd-timesyncd
systemctl is-enabled systemd-timesyncd
```

```text
inactive
enabled
```

Arrêté, mais toujours activé. Redémarrez-le, puis désactivez-le :

```bash
sudo systemctl start systemd-timesyncd
sudo systemctl disable systemd-timesyncd
systemctl is-active systemd-timesyncd
systemctl is-enabled systemd-timesyncd
```

```text
Removed '/etc/systemd/system/sysinit.target.wants/systemd-timesyncd.service'.
Removed '/etc/systemd/system/dbus-org.freedesktop.timesync1.service'.
active
disabled
```

Il tourne, mais ne repartira pas au prochain démarrage. Remettez-le comme avant :

```bash
sudo systemctl enable systemd-timesyncd
```

## 👥 5. Les groupes

Le démon écoute sur un fichier spécial, le *socket*. Regardez qui peut s'en servir :

```bash
ls -l /var/run/docker.sock
```

```text
srw-rw---- 1 root docker 0 Dec  8 19:51 /var/run/docker.sock
```

Seuls `root` et les membres du groupe `docker` peuvent. La commande `id` donne les
groupes d'un compte. Entraînez-vous avec un compte d'essai et le groupe `adm` :

```bash
sudo useradd -m essai
id essai
```

```text
uid=1002(essai) gid=1002(essai) groups=1002(essai)
```

```bash
sudo usermod -aG adm essai
id essai
```

```text
uid=1002(essai) gid=1002(essai) groups=1002(essai),4(adm)
```

`-aG` **ajoute** un groupe. Sans le `a`, la liste des groupes est remplacée. Un compte
connecté ne voit son nouveau groupe qu'après s'être reconnecté.

## ✅ 6. La preuve

Quand le moteur est en état, une commande le prouve : `docker run hello-world`. Elle
télécharge une petite image, lance un conteneur et affiche `Hello from Docker!`. Vous
la ferez dans le challenge, avec une autre image.

## 🧹 Nettoyage

```bash
sudo userdel -r essai
```

Le message `mail spool (/var/mail/essai) not found` est normal.

## 🎯 Le challenge

À vous : rendez ce moteur utilisable, aujourd'hui et après un redémarrage, puis
prouvez qu'il lance un conteneur.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-verifier-son-moteur
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-verifier-son-moteur
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-verifier-son-moteur
```
