# Un tag se déplace, un digest non

Publier deux fois sous le même tag remplace ce que le tag désigne. Le **digest** désigne toujours le même contenu.

Page associée : [Publier et récupérer une image de façon maîtrisée](https://www.stephane-robert.info/docs/conteneurs/registres/docker-hub/).

## 🔧 Avant de commencer

```bash
dsoxlab run registry-tag-contre-digest
```

Le lab prépare ses fichiers dans `/opt/lab-registry-digest`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗄️ 1. Lancer un registre d'essai

```bash
mkdir essai-digest
cd essai-digest
```

Tout se passe dans un dossier d'essai.

```bash
docker run -d --name essai-depot-digest -p 127.0.0.1:5098:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

Un **registre** est le serveur où l'on publie les images. Celui-ci n'écoute que sur votre machine.

## 🅰️ 2. Publier la version A

```bash
echo 'version A' > version.txt
```

L'image affiche sa version.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY version.txt /version.txt
CMD cat /version.txt
```

```bash
docker build -q -t 127.0.0.1:5098/essai/carnet:prod .
docker push 127.0.0.1:5098/essai/carnet:prod
```

```text
sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
The push refers to repository [127.0.0.1:5098/essai/carnet]
2dc7b1b94073: Pushed
4e1d021f0b6e: Pushed
44136fa355b3: Pushed
7b229517ed22: Pushed
prod: digest: sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d size: 855
```

**Notez le digest** de la dernière ligne.

## 🅱️ 3. Publier la version B sous le même tag

```bash
echo 'version B' > version.txt
docker build -q -t 127.0.0.1:5098/essai/carnet:prod .
docker push -q 127.0.0.1:5098/essai/carnet:prod
docker run --rm 127.0.0.1:5098/essai/carnet:prod
```

```text
sha256:05005ae9f461f18d1e1ab39a0b6202928e05eef801a37bae9aa1f91c135caa4e
127.0.0.1:5098/essai/carnet:prod
version B
```

Le tag `prod` donne maintenant B.

## 📌 4. Retrouver A par son digest

```bash
docker run --rm 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
```

```text
Unable to find image '127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d' locally
127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d: Pulling from essai/carnet
2dc7b1b94073: Pulling fs layer
7b229517ed22: Pulling fs layer
2dc7b1b94073: Already exists
7b229517ed22: Already exists
4e1d021f0b6e: Download complete
44136fa355b3: Already exists
2dc7b1b94073: Pull complete
Digest: sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
Status: Downloaded newer image for 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d
version A
```

Après le `@` vient le digest. A est toujours là.

## 🏃 5. Lancer un conteneur par digest

```bash
docker run -d --name essai-par-tag 127.0.0.1:5098/essai/carnet:prod sleep 600
docker run -d --name essai-par-digest 127.0.0.1:5098/essai/carnet@sha256:57351e8e11ac203434ed093b9cbe0649916cc7cfeea78de3f6615587e7d4e10d sleep 600
docker ps --filter name=essai-par
```

```text
34f4db5cf259...
f7171e7ae894...
CONTAINER ID   IMAGE                              COMMAND       CREATED                  STATUS                  PORTS     NAMES
f7171e7ae894   127.0.0.1:5098/essai/carnet        "sleep 600"   Less than a second ago   Up Less than a second             essai-par-digest
34f4db5cf259   127.0.0.1:5098/essai/carnet:prod   "sleep 600"   Less than a second ago   Up Less than a second             essai-par-tag
```

La colonne `IMAGE` montre la référence utilisée au démarrage. Recréé demain, le conteneur lancé par tag peut changer de contenu. L'autre non.

## 🧹 Nettoyage

```bash
docker rm -f essai-par-tag essai-par-digest essai-depot-digest
docker rmi -f $(docker images -q 127.0.0.1:5098/essai/carnet)
cd
rm -r essai-digest
```

Les conteneurs, le registre, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : le tag `stable` a bougé, il faut revenir à la première livraison.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge registry-tag-contre-digest
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run registry-tag-contre-digest
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check registry-tag-contre-digest
```
