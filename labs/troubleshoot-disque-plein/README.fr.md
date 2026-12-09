# Libérer un espace plein sans recréer le conteneur

Quand un dossier est plein, on cherche **ce qui le remplit**, on supprime le fichier fautif, et on garde tout le reste.

Page associée : [Faire tourner les journaux, et reprendre du disque](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/journaux-et-espace-disque/).

## 🔧 Avant de commencer

```bash
dsoxlab run troubleshoot-disque-plein
```

Le lab prépare un service dans `/opt/dsoxlab-troubleshoot-disque-plein`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧱 1. Un petit espace en mémoire

```bash
docker run -d --name essai-plein --tmpfs /coffre:size=4m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-plein sh -c 'echo precieux > /coffre/recu.txt'
```

```text
a87aeab07aba...
```

`--tmpfs` crée un dossier de 4 Mo en mémoire. On y range un reçu à garder.

## 🍰 2. Le remplir

```bash
docker exec essai-plein dd if=/dev/zero of=/coffre/remplissage bs=1M count=10
```

```text
dd: error writing '/coffre/remplissage': No space left on device
4+0 records in
3+0 records out
4190208 bytes (4.0MB) copied, 0.001400 seconds, 2.8GB/s
```

`dd` écrit des zéros. Il s'arrête quand l'espace est plein : `No space left on device`.

## 🚨 3. Le symptôme

```bash
docker exec essai-plein sh -c 'echo test > /coffre/nouveau'
```

```text
sh: write error: No space left on device
```

Plus rien ne s'écrit.

## 🔎 4. Chercher ce qui prend la place

```bash
docker exec essai-plein df -h /coffre
docker exec essai-plein ls -l /coffre
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.0M      4.0M         0 100% /coffre
total 4096
-rw-r--r--    1 root     root             0 Dec  9 04:52 nouveau
-rw-r--r--    1 root     root             9 Dec  9 04:52 recu.txt
-rw-r--r--    1 root     root       4190208 Dec  9 04:52 remplissage
```

`df` montre l'occupation à 100 %. `ls -l` donne la taille de chaque fichier : un seul est énorme.

## 🧹 5. Supprimer seulement celui-là

```bash
docker exec essai-plein rm /coffre/remplissage
docker exec essai-plein df -h /coffre
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     4.0M      4.0K      4.0M   0% /coffre
```

L'espace est revenu. Pas besoin de recréer le conteneur, ni d'agrandir quoi que ce soit.

## ✅ 6. Le reste est intact

```bash
docker exec essai-plein cat /coffre/recu.txt
docker exec essai-plein sh -c 'echo test > /coffre/nouveau && echo ecriture-ok'
```

```text
precieux
ecriture-ok
```

## 🧹 Nettoyage

```bash
docker rm -f essai-plein
```

Le conteneur d'essai a disparu.

## 🎯 Le challenge

À vous : un service ne peut plus écrire dans son espace. Libérez-le sans rien perdre.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge troubleshoot-disque-plein
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run troubleshoot-disque-plein
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check troubleshoot-disque-plein
```
