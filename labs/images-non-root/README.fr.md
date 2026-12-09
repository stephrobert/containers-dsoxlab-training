# Faire tourner une image sans root

`USER` change l'utilisateur du conteneur. Il ne donne aucun droit sur les fichiers : c'est à vous de le faire.

Page associée : [Utilisateur et permissions dans une image](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/utilisateur-et-permissions/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-non-root
```

Le lab prépare un projet dans `/opt/lab-nonroot/appli`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 👑 1. Par défaut, vous êtes root

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
```

```text
uid=0(root) gid=0(root) groups=0(root),0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
```

`uid=0` est le numéro de root.

## 🧱 2. Ajouter USER, et constater la casse

```bash
mkdir essai-droits
cd essai-droits
```

Tout se passe dans un dossier d'essai.

`USER 30100` choisit l'utilisateur par son numéro. `CMD` est la commande lancée au démarrage.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN mkdir /notes
USER 30100
CMD touch /notes/a.txt && echo ecrit
```

```bash
docker build -q -t essai-droits:1 .
docker run --rm essai-droits:1
```

```text
sha256:194ed6c220f7...
touch: /notes/a.txt: Permission denied
```

Le dossier `/notes` a été créé par root, avant `USER`. L'utilisateur 30100 ne peut pas y écrire.

## 🔑 3. Donner le dossier au bon utilisateur

`chown 30100` rend cet utilisateur propriétaire du dossier. Il faut le faire avant `USER`.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN mkdir /notes && chown 30100 /notes
USER 30100
CMD touch /notes/a.txt && echo ecrit
```

```bash
docker build -q -t essai-droits:2 .
docker run --rm essai-droits:2
```

```text
sha256:347abd07cd6a...
ecrit
```

```bash
docker run --rm essai-droits:2 ls -ld /notes
```

```text
drwxr-xr-x    2 30100    root          4096 Dec  8 23:25 /notes
```

La troisième colonne est le propriétaire. Les autres utilisateurs n'ont pas le droit d'écrire (`r-x` à la fin).

## 📄 4. Copier un fichier avec le bon propriétaire

```bash
echo bonjour > message.txt
```

Sans `--chown`, un fichier copié appartient à root.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --chown=30100 message.txt /notes/
USER 30100
```

```bash
docker build -q -t essai-droits:3 .
docker run --rm essai-droits:3 ls -l /notes
```

```text
sha256:199bafa41659...
total 4
-rw-rw-r--    1 30100    30100            8 Dec  8 23:25 message.txt
```

## 🔢 5. Pourquoi un numéro

```bash
docker image inspect essai-droits:3
```

```text
            "User": "30100",
```

L'image déclare `30100`. Un outil peut vérifier que ce n'est pas root sans ouvrir l'image. Avec un nom, il ne le pourrait pas.

## 🛠️ 6. Entrer en root pour dépanner

```bash
docker run -d --name essai-diag essai-droits:3 sleep 600
docker exec essai-diag id
docker exec -u 0 essai-diag id
```

```text
ac772669db75...
uid=30100 gid=0(root) groups=0(root)
uid=0(root) gid=0(root) groups=0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
```

`-u 0` lance la commande en root, même si l'image dit autre chose. `USER` est un choix par défaut, pas une protection.

## 🧹 Nettoyage

```bash
docker rm -f essai-diag
cd
rm -r essai-droits
docker rmi essai-droits:1 essai-droits:2 essai-droits:3
```

Le conteneur, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une application doit tourner sans root et continuer d'écrire son journal.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-non-root
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-non-root
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-non-root
```
