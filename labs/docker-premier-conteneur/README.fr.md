# Lancer, arrêter, supprimer : trois verbes différents

Un conteneur arrêté existe encore. C'est la première surprise avec Docker, et ce cours
vous la montre sur des conteneurs d'essai. Vous travaillez sur la machine `docker.lab`.

Page associée : [Lancer un conteneur Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-premier-conteneur
```

Vous êtes connecté à `docker.lab`. Le lab prépare une image, `lab-base:1.0`, et deux conteneurs : `vitrine` et `rebut`.
Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Les
identifiants et les durées seront différents chez vous.

## 👀 1. Voir les conteneurs

```bash
docker ps
```

```bash
docker ps -a
```

La première commande montre seulement les conteneurs **en marche** : `vitrine`.
Avec `-a` (*all*), on voit aussi les conteneurs arrêtés : `rebut` apparaît, avec
l'état `Exited`.

## ▶️ 2. Un conteneur qui s'arrête tout de suite

```bash
docker run --name essai-court lab-base:1.0 echo bonjour
```

```text
bonjour
```

`docker run` crée un conteneur à partir d'une image puis le démarre. `--name` lui
donne un nom. Les mots après l'image sont la commande à exécuter.

```bash
docker ps -a
```

`essai-court` est dans l'état `Exited (0)`. Un conteneur vit aussi longtemps que sa
commande : `echo` a fini, le conteneur s'arrête. Le `0` signifie « sans erreur ».

```bash
docker logs essai-court
```

```text
bonjour
```

Ses **journaux** sont tout ce que sa commande a affiché. Ils restent lisibles après
l'arrêt.

## 🔁 3. Un conteneur qui reste en marche

```bash
docker run -d --name essai-long lab-base:1.0 sleep 600
docker ps
```

`sleep 600` attend dix minutes, donc le conteneur reste en marche. `-d` (*detach*)
le lance en arrière-plan et vous rend le terminal.

## ⏸️ 4. Arrêter, puis redémarrer

```bash
docker stop essai-long
docker ps -a
```

L'arrêt prend une dizaine de secondes : `sleep` ignore la demande, et Docker finit
par le forcer. D'où le code `137`. Le conteneur est arrêté, mais **toujours là**.

```bash
docker start essai-long
```

C'est le même conteneur qui repart, avec son nom et ses fichiers.

## 🪪 5. Un nom déjà pris

```bash
docker run --name essai-court lab-base:1.0 echo encore
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-court" is already in use by container "0aeb51683cf9...".
```

`essai-court` est arrêté, mais il garde son nom. Pour réutiliser ce nom, supprimez
d'abord le conteneur :

```bash
docker rm essai-court
docker run --name essai-court lab-base:1.0 echo encore
```

## 🗑️ 6. Supprimer

```bash
docker rm essai-long
```

```text
Error response from daemon: cannot remove container "essai-long": container is running: stop the container before removing or force remove
```

Docker refuse de supprimer un conteneur en marche. Arrêtez-le d'abord :

```bash
docker stop essai-long
docker rm essai-long essai-court
```

## 🧹 Vérifier le ménage

```bash
docker ps -a
```

Il ne doit plus rester de conteneur `essai-`. `vitrine` et `rebut` sont toujours là.

## 🎯 Le challenge

À vous : trois conteneurs doivent finir dans trois états différents.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-premier-conteneur
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-premier-conteneur
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-premier-conteneur
```
