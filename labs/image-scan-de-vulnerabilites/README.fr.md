# Bloquer une image sur un inventaire fiable

Un scan lit la liste des paquets d'une image. Si la liste est fausse, le verdict l'est aussi. Ce cours montre cinq façons de se tromper, et comment les éviter.

Page associée : [Vérifier ce que contient une image, et qui l'a signée](https://www.stephane-robert.info/docs/conteneurisation/supply-chain-images/).

## 🔧 Avant de commencer

```bash
dsoxlab run image-scan-de-vulnerabilites
```

Le lab prépare un service dans `/opt/lab-image-scan`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📦 1. Lire les paquets sans lancer l'image

```bash
mkdir essai-preuve
cd essai-preuve
```

Tout se passe dans un dossier d'essai.

```bash
docker create --name essai-lecture alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a > /dev/null
docker export essai-lecture | tar -xO lib/apk/db/installed > inventaire.txt
grep -c '^P:' inventaire.txt
```

```text
16
```

`docker create` prépare le conteneur sans le démarrer. `docker export` sort ses fichiers, `tar -xO` en extrait un seul vers la sortie : la base des paquets Alpine. Ici, 16 paquets (lignes `P:`).

```bash
grep '^P:zlib$' inventaire.txt
echo "code : $?"
```

```text
P:zlib
code : 0
```

`zlib` est dans la liste. `grep` rend `0` quand il trouve, `1` sinon : c'est le code qu'une barrière peut lire.

## 🕳️ 2. Un inventaire effacé ne prouve rien

Cette image retire sa base de paquets. Les bibliothèques sont toujours là, mais la liste a disparu.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN rm /lib/apk/db/installed
```

```bash
docker build -q -t essai-sans . > /dev/null
docker create --name essai-lecture2 essai-sans > /dev/null
docker export essai-lecture2 | tar -xO lib/apk/db/installed > vide.txt
grep -c '^P:' vide.txt
```

```text
tar: lib/apk/db/installed: Not found in archive
tar: Exiting with failure status due to previous errors
0
```

`tar` signale que le fichier manque, et `grep` compte `0` paquet. Un script qui ne teste que « zlib est-il absent ? » conclura à tort que tout va bien.

```bash
test -s vide.txt
echo "code : $?"
```

```text
code : 1
```

`test -s` vaut vrai si le fichier n'est pas vide. Code `1` : inventaire vide, donc **refuser**. Sans inventaire, on ne sait pas.

## 🔢 3. Comparer des versions

```bash
printf '3.0.9\n3.0.17\n' | sort
printf '3.0.9\n3.0.17\n' | sort -V
```

```text
3.0.17
3.0.9
3.0.9
3.0.17
```

Trié comme du texte, `3.0.17` passe avant `3.0.9`. `sort -V` compare les nombres : c'est lui qu'il faut pour des versions.

## 🚪 4. Ne pas perdre le refus

Une barrière minimale : elle affiche la raison et refuse avec le code `1`.

```bash
nano barriere.sh
```

```bash
echo "paquet interdit : zlib"
exit 1
```

```bash
bash barriere.sh | tee rapport.txt
echo "code : $?"
```

```text
paquet interdit : zlib
code : 0
```

On garde un rapport avec `tee`, mais le code affiché est `0` : c'est celui de `tee`, pas celui de la barrière. Le refus est perdu.

```bash
bash -c 'set -o pipefail; bash barriere.sh | tee rapport.txt'
echo "code : $?"
```

```text
paquet interdit : zlib
code : 1
```

Avec `set -o pipefail`, le tube rend le code de la première commande en échec : `1`.

## ⏳ 5. Un rapport trop vieux

```bash
touch -d '2 days ago' vieux.txt
find vieux.txt rapport.txt -mmin +1440
```

```text
vieux.txt
```

`find -mmin +1440` ne garde que les fichiers vieux de plus de 1440 minutes, soit 24 heures. Seul `vieux.txt` est affiché : un rapport de cet âge ne vaut plus comme preuve.

## 🧹 Nettoyage

```bash
docker rm -f essai-lecture essai-lecture2
docker rmi essai-sans
cd
rm -r essai-preuve
```

Les conteneurs, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : scanner deux images fournies, garder les rapports tels quels, et écrire une barrière qui refuse l'une et accepte l'autre.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge image-scan-de-vulnerabilites
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run image-scan-de-vulnerabilites
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check image-scan-de-vulnerabilites
```
