# Faire tourner un service sous un compte sans root

En mode **rootless**, le démon Docker tourne sous un compte ordinaire, comme un service de ce compte. On apprend ici à piloter ce genre de service.

Page associée : [Exécuter Docker en rootless](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/rootless/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-rootless
```

Le lab prépare un compte `dsoxlab-rootless` et son service. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 👤 1. Un compte et sa session permanente

```bash
sudo useradd -m -s /bin/bash essai-r
sudo loginctl enable-linger essai-r
id -u essai-r
```

```text
1002
```

`enable-linger` laisse les services du compte tourner sans qu'il soit connecté. Le numéro affiché est son UID.

## 📝 2. Un service à lui

Un service qui ne fait qu'attendre. Le dossier habituel est `~/.config/systemd/user/` du compte.

```bash
nano essai.service
```

```ini
[Service]
ExecStart=/bin/sleep 900

[Install]
WantedBy=default.target
```

```bash
sudo -u essai-r mkdir -p /home/essai-r/.config/systemd/user
sudo cp essai.service /home/essai-r/.config/systemd/user/
```

## ▶️ 3. Le démarrer depuis votre compte

```bash
sleep 3
sudo systemctl --user -M essai-r@ daemon-reload
sudo systemctl --user -M essai-r@ start essai
sudo systemctl --user -M essai-r@ is-active essai
```

```text
active
```

`--user` : un service d'utilisateur. `-M essai-r@` : celui de ce compte.

## 🔍 4. Il n'existe pas pour le système

```bash
systemctl is-active essai
ps -o user,pid,cmd -C sleep
```

```text
inactive
USER         PID CMD
essai-r    29260 /bin/sleep 900
```

`inactive` côté système, et le processus appartient bien à `essai-r`.

## 🧮 5. Pourquoi c'est plus sûr

```bash
sudo -u essai-r unshare -U -r id -u
grep essai-r /etc/subuid
```

```text
0
essai-r:231072:65536
```

`unshare -U -r` ouvre un espace où ce compte **se croit** root (`0`), sans l'être sur la machine. `/etc/subuid` lui réserve d'autres numéros pour ses conteneurs. Pour viser son moteur : la variable `DOCKER_HOST`, avec le socket sous `/run/user/UID/`.

## 🧹 Nettoyage

```bash
sudo systemctl --user -M essai-r@ stop essai
sudo loginctl disable-linger essai-r
sudo loginctl terminate-user essai-r
sleep 5
sudo userdel -r essai-r
rm essai.service
```

Le compte d'essai et son service ont disparu.

## 🎯 Le challenge

À vous : un second moteur est prêt, il reste à démarrer son service.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-rootless
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-rootless
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-rootless
```
