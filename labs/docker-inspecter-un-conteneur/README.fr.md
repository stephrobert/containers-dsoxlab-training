# Interroger un conteneur en marche

Un conteneur tourne et vous voulez savoir ce qu'il fait. Tout se demande à Docker,
sans arrêter le conteneur. Vous allez poser une question à la fois à un serveur web.

Page associée : [Inspecter un conteneur en marche](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/inspecter-un-conteneur/).

## 🔧 Avant de commencer

```bash
dsoxlab run docker-inspecter-un-conteneur
```

Vous êtes connecté à `docker.lab`. Le conteneur `greffier` sert au challenge : n'y touchez pas pendant le cours.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## ▶️ Lancer un serveur d'essai

```bash
docker run -d --name essai-web -e MODE=demo -p 8099:80 nginx:1.30-alpine
```

`-e` donne une variable d'environnement. `-p 8099:80` relie le port 8099 de la
machine au port 80 du conteneur.

```bash
curl -I http://localhost:8099
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.8
...
```

## 📜 1. Qu'a-t-il écrit ?

```bash
docker logs essai-web
```

Vous voyez son démarrage puis chaque visite. Pour la dernière ligne seulement :

```bash
docker logs --tail 1 essai-web
```

```text
172.17.0.1 - - [08/Dec/2026:19:52:01 +0000] "HEAD / HTTP/1.1" 200 0 "-" "curl/8.14.1" "-"
```

## 🚪 2. Sur quel port répond-il ?

```bash
docker port essai-web
```

```text
80/tcp -> 0.0.0.0:8099
80/tcp -> [::]:8099
```

À gauche le port du conteneur, à droite l'adresse et le port de la machine, en IPv4
puis en IPv6.

## 🌐 3. Quelle est son adresse ?

`docker inspect` affiche toute la fiche du conteneur, qui est longue. `--format`
choisit une seule information, en suivant son chemin dans la fiche :

```bash
docker inspect essai-web --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

```text
172.17.0.2
```

`bridge` est le nom du réseau par défaut. La même méthode lit les variables :

```bash
docker inspect essai-web --format '{{.Config.Env}}'
```

```text
[MODE=demo PATH=/usr/local/sbin:/usr/local/bin:... NGINX_VERSION=1.30.8 ...]
```

Les variables s'affichent en clair : n'y mettez pas de mot de passe.

## 📁 4. Quels fichiers a-t-il modifiés ?

```bash
docker exec essai-web touch /tmp/essai.txt
docker diff essai-web
```

```text
C /etc
C /etc/nginx
...
A /run/nginx.pid
...
A /tmp/essai.txt
```

`A` signale un fichier ajouté, `C` un élément modifié par rapport à l'image.

## 📤 5. Sortir un fichier

```bash
docker cp essai-web:/etc/nginx/nginx.conf .
ls -l nginx.conf
```

```text
-rw-r--r-- 1 ansible ansible 644 Nov 19 20:38 nginx.conf
```

Le fichier est copié dans votre répertoire courant, sans rien modifier dans le
conteneur.

## 🧹 Nettoyage

```bash
docker rm -f essai-web
docker rmi nginx:1.30-alpine
rm nginx.conf
```

## 🎯 Le challenge

À vous : un conteneur inconnu tourne. Retrouvez ce qu'il a annoncé, comment on
l'atteint, et sortez un de ses fichiers, sans l'arrêter.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge docker-inspecter-un-conteneur
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run docker-inspecter-un-conteneur
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check docker-inspecter-un-conteneur
```
