# Régler le démon Docker

Le **démon** est le programme qui gère les conteneurs. Ses réglages sont dans `/etc/docker/daemon.json` et valent pour toute la machine.

Page associée : [Administrer le démon et ses contextes](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/daemon-config/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-configurer-le-demon
```

Le lab prépare ses objets sur `docker.lab`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 💾 1. Garder une copie

```bash
mkdir essai-demon
cd essai-demon
```

Tout se passe dans un dossier d'essai.

```bash
ls /etc/docker
sudo cp /etc/docker/daemon.json . 2>/dev/null; ls
```

```text
certs.d
```

Avant toute modification, copiez le fichier s'il existe. **S'il contient déjà des réglages, gardez-les** : on ajoute, on ne remplace pas.

## ✍️ 2. Vérifier un fichier avant de l'installer

Voici un fichier avec une faute : la virgule en trop.

```bash
nano essai.json
```

```json
{
  "log-driver": "json-file",
}
```

```bash
sudo dockerd --validate --config-file essai.json
```

```text
unable to configure the Docker daemon with file essai.json: invalid JSON: invalid character '}' looking for beginning of object key string
```

`--validate` relit le fichier sans toucher au démon.

## 📜 3. Écrire les bons réglages

Chaque fichier de journal fera 5 Mo au plus, et quatre seront gardés. Les valeurs sont des textes, entre guillemets.

```bash
nano essai.json
```

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "5m",
    "max-file": "4"
  }
}
```

```bash
sudo dockerd --validate --config-file essai.json
```

```text
configuration OK
```

## 🔁 4. Installer et redémarrer

```bash
sudo cp essai.json /etc/docker/daemon.json
sudo systemctl reset-failed docker
sudo systemctl restart docker
systemctl is-active docker
```

```text
active
```

Les réglages de journaux ne sont pris qu'au redémarrage. Après plusieurs redémarrages rapprochés, systemd refuse de relancer Docker : `reset-failed` remet son compteur à zéro.

## 🔎 5. Les nouveaux conteneurs en profitent

```bash
docker run -d --name essai-journal alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-journal
```

```text
                "Type": "json-file",
                    "max-file": "4",
                    "max-size": "5m"
```

Un conteneur déjà créé garde ses anciens réglages : il faut le recréer.

## 🧹 Nettoyage

```bash
docker rm -f essai-journal
if [ -f ~/essai-demon/daemon.json ]; then sudo cp ~/essai-demon/daemon.json /etc/docker/; else sudo rm /etc/docker/daemon.json; fi
sudo systemctl reset-failed docker
sudo systemctl restart docker
cd
rm -rf essai-demon
```

Les réglages d'origine sont revenus, le conteneur et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : tout nouveau conteneur doit avoir un journal limité, sans option au lancement.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-configurer-le-demon
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-configurer-le-demon
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-configurer-le-demon
```
