# Mettre à jour Docker sans arrêter les conteneurs

Mettre à jour le moteur redémarre le démon. Avec **live-restore**, les conteneurs continuent de tourner pendant ce temps.

Page associée : [Mettre à jour le moteur et sauvegarder sa configuration](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/mettre-a-jour-le-moteur/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-mettre-a-jour-le-moteur
```

Le lab prépare un moteur plus ancien et un service qui tourne. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔭 1. Voir les versions

```bash
docker version
```

```text
Client: Docker Engine - Community
 Version:           29.9.2
Server: Docker Engine - Community
  Version:          29.9.2
  Version:          v2.4.2
  Version:          1.5.2
  Version:          0.19.0
```

```bash
apt-cache madison docker-ce | head -n 3
```

```text
 docker-ce | 5:29.10.1-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
 docker-ce | 5:29.10.0-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
 docker-ce | 5:29.9.3-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
```

La deuxième colonne est le nom exact d'une version, celui qu'`apt` attend. La plus récente est en haut : ce n'est pas forcément celle qu'on veut.

## 📌 2. Bloquer les paquets

```bash
sudo apt-mark hold curl
apt-mark showhold
sudo apt-mark unhold curl
```

```text
curl set on hold.
containerd.io
curl
docker-buildx-plugin
docker-ce
docker-ce-cli
docker-ce-rootless-extras
docker-compose-plugin
Canceled hold on curl.
```

`hold` empêche la mise à jour d'un paquet, `unhold` lève le blocage. On s'entraîne sur `curl` pour ne pas toucher à ceux de Docker.

## 🧪 3. Simuler avant d'agir

```bash
apt-get -s install docker-ce
```

```text
The following held packages will be changed:
The following packages will be upgraded:
1 upgraded, 0 newly installed, 0 to remove and 5 not upgraded.
Inst docker-ce [5:29.9.2-1~debian.13~trixie] (5:29.10.1-1~debian.13~trixie Docker CE:trixie [amd64])
```

`-s` simule : rien n'est installé. Un paquet bloqué est signalé. Pour une version précise, écrivez `docker-ce=NOM_EXACT`, et de même pour `docker-ce-cli`, après `unhold`.

## 💾 4. Sauvegarder la configuration

```bash
mkdir essai-demon
cd essai-demon
```

Tout se passe dans un dossier d'essai.

```bash
sudo cp /etc/docker/daemon.json . 2>/dev/null; ls
```

## 🛟 5. Activer live-restore

Si votre `daemon.json` contient déjà des réglages, **ajoutez** la ligne sans effacer les autres.

```bash
nano essai.json
```

```json
{
  "live-restore": true
}
```

```bash
sudo cp essai.json /etc/docker/daemon.json
sudo systemctl reload docker
sleep 2
docker info
```

```text
 Live Restore Enabled: true
```

`reload` relit ce réglage sans redémarrer.

## 💓 6. Prouver que le conteneur survit

```bash
docker run -d --name essai-temoin alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
sleep 5
sudo systemctl reset-failed docker
sudo systemctl restart docker
sleep 3
docker ps --filter name=essai-temoin
```

```text
2c9c57cd2ce1...
CONTAINER ID   IMAGE           COMMAND       CREATED         STATUS         PORTS     NAMES
2c9c57cd2ce1   alpine:3.24.3   "sleep 600"   9 seconds ago   Up 9 seconds             essai-temoin
```

`STATUS` compte toujours depuis le premier démarrage : le conteneur n'a pas été arrêté. **Ne redémarrez jamais le démon sans live-restore actif** sur une machine qui porte un service à ne pas couper.

## 🧹 Nettoyage

```bash
docker rm -f essai-temoin
if [ -f daemon.json ]; then sudo cp daemon.json /etc/docker/; else sudo rm /etc/docker/daemon.json; fi
sudo systemctl reload docker
cd
rm -rf essai-demon
```

La configuration d'origine est revenue, le conteneur et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : monter le moteur à une version précise sans arrêter le service.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-mettre-a-jour-le-moteur
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-mettre-a-jour-le-moteur
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-mettre-a-jour-le-moteur
```
