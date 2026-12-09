# Savoir si un conteneur travaille encore

`Up` veut seulement dire que le processus tourne. Une **sonde** est une commande que Docker rejoue pour savoir si le service fait son travail.

Page associée : [Tester le contrat d'une image](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/tester-une-image/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-healthcheck
```

Le lab prépare un projet dans `/opt/lab-sante/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🩺 1. Écrire une sonde

```bash
mkdir essai-sonde
cd essai-sonde
```

Tout se passe dans un dossier d'essai.

`--interval` est le temps entre deux contrôles. `--retries` est le nombre d'échecs de suite avant de déclarer le conteneur malade. La commande réussit : sain. Elle échoue : malade.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
HEALTHCHECK --interval=2s --retries=2 CMD test -f /tmp/ok
CMD touch /tmp/ok && sleep 600
```

```bash
docker build -q -t essai-sonde:1 .
docker run -d --name essai-sante essai-sonde:1
```

```text
sha256:e0c3860e7e8b...
7f719e3e5d38...
```

## 🟢 2. Lire l'état

```bash
sleep 5
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED         STATUS                   PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   5 seconds ago   Up 5 seconds (healthy)             essai-sante
```

La colonne `STATUS` ajoute `(healthy)`.

## 🔴 3. Le rendre malade

```bash
docker exec essai-sante rm /tmp/ok
sleep 8
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                      PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   14 seconds ago   Up 13 seconds (unhealthy)             essai-sante
```

`(unhealthy)`, et pourtant le conteneur est toujours `Up`. Docker ne le redémarre pas.

## 🔁 4. Il redevient sain

```bash
docker exec essai-sante touch /tmp/ok
sleep 5
docker ps --filter name=essai-sante
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                    PORTS     NAMES
7f719e3e5d38   essai-sonde:1   "/bin/sh -c 'touch /…"   19 seconds ago   Up 18 seconds (healthy)             essai-sante
```

La sonde décrit l'état du moment.

## ⏱️ 5. Mesurer l'âge d'un fichier

```bash
docker exec essai-sante sleep 3
docker exec essai-sante date +%s
docker exec essai-sante stat -c %Y /tmp/ok
```

```text
1796772348
1796772340
```

`date +%s` donne l'heure actuelle en secondes, `stat -c %Y` l'heure de dernière modification du fichier. La différence est son âge. Un fichier peut exister et ne plus être mis à jour depuis longtemps.

## 🧹 Nettoyage

```bash
docker rm -f essai-sante
cd
rm -r essai-sonde
docker rmi essai-sonde:1
```

Le conteneur, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service se tait alors que son processus tourne encore. Votre sonde doit le voir.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-healthcheck
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-healthcheck
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-healthcheck
```
