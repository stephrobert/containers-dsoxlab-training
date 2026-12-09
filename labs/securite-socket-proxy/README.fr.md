# Mettre un filtre devant l'API Docker

Un **proxy** reçoit les demandes à la place du démon et ne laisse passer que celles qu'on a autorisées.

Page associée : [Interposer un proxy devant l'API Docker](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/socket-proxy/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-socket-proxy
```

Le lab prépare des conteneurs témoins et le dossier `/opt/dsoxlab-securite-socket-proxy`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🌐 1. Un réseau à part

```bash
docker pull -q curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93
docker pull -q lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
```

On télécharge d'avance les deux images.

```bash
docker network create --internal essai-api
docker run -d --name essai-cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
```

```text
0f355436528b...
b721c2023884...
```

`--internal` : pas de sortie. Seuls les conteneurs de ce réseau joindront le proxy.

## 🛡️ 2. Le proxy, tout fermé

```bash
docker run -d --name essai-relais --network essai-api \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

Le socket n'est donné qu'au proxy. Aucun port n'est publié.

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/json
```

```text
403
```

`403` : interdit. `-w` affiche le code de la réponse.

## 📖 3. Autoriser la lecture des conteneurs

```bash
docker rm -f essai-relais
docker run -d --name essai-relais --network essai-api -e CONTAINERS=1 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/json
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/images/json
```

```text
200
403
```

Les conteneurs oui (`200`), les images non (`403`).

## ✋ 4. Arrêter reste interdit

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/essai-cible/stop
```

```text
403
```

## ⏹️ 5. Autoriser seulement l'arrêt

```bash
docker rm -f essai-relais
docker run -d --name essai-relais --network essai-api -e CONTAINERS=1 -e ALLOW_STOP=1 \
  -v /var/run/docker.sock:/var/run/docker.sock:ro --read-only --tmpfs /run \
  lscr.io/linuxserver/socket-proxy:3.4.7-r0-ls104@sha256:4e5e59efd3338205561c54262581992036e5a36ccca97d487b1d4ec41f9adc58
sleep 3
```

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/essai-cible/stop
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' -X POST http://essai-relais:2375/containers/create
```

```text
204
403
```

L'arrêt passe (`204`), la création reste refusée (`403`).

## ⚠️ 6. La limite

```bash
docker run --rm --network essai-api curlimages/curl:8.23.0@sha256:3fb7e13e5d179a845c97d78204f3f1064d1907037f26a3ebf91710571151fd93 \
  -s -o /dev/null -w '%{http_code}\n' http://essai-relais:2375/containers/essai-relais/json
```

```text
200
```

Lire les conteneurs donne aussi leur configuration complète, variables d'environnement comprises. Un proxy filtre des chemins, pas le contenu.

## 🧹 Nettoyage

```bash
docker rm -f essai-relais essai-cible
docker network rm essai-api
```

Les conteneurs et le réseau d'essai ont disparu.

## 🎯 Le challenge

À vous : un outil doit lister et arrêter, rien de plus.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-socket-proxy
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-socket-proxy
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-socket-proxy
```
