# L'anatomie d'une image : couches et configuration

Une image est une pile de couches de fichiers, accompagnée d'une configuration. Vous
allez en construire une et l'ouvrir.

Page associée : [Images, conteneurs et registres](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/anatomie/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-anatomie-dune-image
```

Vous êtes connecté à `docker.lab`. Pendant le cours, ne touchez pas à `greffe:1.0` et `greffe:2.0` : c'est pour le challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## 🏗️ 1. Construire une image

```bash
mkdir ~/essai-couches
cd ~/essai-couches
```

```bash
nano Dockerfile
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
FROM alpine:3.24
RUN echo un > /un.txt
ENV COULEUR=bleu
LABEL auteur=moi
```

```bash
docker build -t essai-image:1 .
```

## 📚 2. Voir l'histoire de l'image

```bash
docker history essai-image:1
```

```text
IMAGE          CREATED        CREATED BY                                      SIZE
b6e09c5663d9   1 second ago   LABEL auteur=moi                                0B
<missing>      1 second ago   ENV COULEUR=bleu                                0B
<missing>      1 second ago   RUN /bin/sh -c echo un > /un.txt # buildkit     8.19kB
<missing>      4 weeks ago    CMD ["/bin/sh"]                                 0B
<missing>      4 weeks ago    ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…   9.09MB
```

Lisez de bas en haut. `ENV`, `LABEL` et `CMD` pèsent `0B` : ils ne changent aucun
fichier. Seuls `ADD` et `RUN` ajoutent ici une **couche** de fichiers.

## 🔢 3. Compter les couches

```bash
docker image inspect essai-image:1 --format '{{len .RootFS.Layers}}'
```

```text
2
```

`len` compte les éléments. Sans lui, on voit la liste, une empreinte par couche :

```bash
docker image inspect essai-image:1 --format '{{.RootFS.Layers}}'
```

```text
[sha256:75f1d9657d88... sha256:ed413fbed168...]
```

## ⚙️ 4. Lire la configuration

```bash
docker image inspect essai-image:1 --format '{{.Config.Env}}'
```

```text
[PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin COULEUR=bleu]
```

```bash
docker image inspect essai-image:1 --format '{{.Config.Labels}}'
```

```text
map[auteur:moi]
```

## ♻️ 5. Des couches partagées

Changez le `Dockerfile`, en gardant les deux premières lignes :

```bash
nano Dockerfile
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
FROM alpine:3.24
RUN echo un > /un.txt
RUN echo deux > /deux.txt
```

```bash
docker build -t essai-image:2 .
docker image inspect essai-image:2 --format '{{.RootFS.Layers}}'
```

```text
[sha256:75f1d9657d88... sha256:ed413fbed168... sha256:4f42b35f3596...]
```

Les deux premières empreintes sont **les mêmes** : ces couches ne sont stockées qu'une
fois. Additionner la taille des images compte donc deux fois la même chose.

## 🧹 Nettoyage

```bash
docker rmi essai-image:1 essai-image:2
cd ~
rm -r ~/essai-couches
```

## 🎯 Le challenge

À vous : compter les couches de deux images et retrouver une information dans leur
configuration.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-anatomie-dune-image
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-anatomie-dune-image
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-anatomie-dune-image
```
