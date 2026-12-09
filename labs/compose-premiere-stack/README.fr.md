# Écrire sa première stack Compose

**Compose** décrit plusieurs conteneurs dans un seul fichier, `compose.yaml`, et les démarre ensemble. Cet ensemble s'appelle une **stack**.

Page associée : [Décrire une application avec Compose : une première stack](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-premiere-stack
```

Le lab prépare ses images et le dossier `/opt/lab-compose-first`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Écrire le fichier

```bash
mkdir essai-pile
cd essai-pile
```

Tout se passe dans un dossier d'essai.

`services` liste les conteneurs, `image` ce qu'ils exécutent, `ports` ce qui est ouvert sur votre machine, `networks` le réseau qu'ils partagent. L'indentation compte : deux espaces.

```bash
nano compose.yaml
```

```yaml
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    ports:
      - "127.0.0.1:8095:80"
    networks:
      - interne
  client:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    networks:
      - interne
networks:
  interne:
```

## ✅ 2. Vérifier avant de lancer

```bash
docker compose config --services
```

```text
client
web
```

Si le fichier est mal écrit, Compose le dit ici.

## 🚀 3. Démarrer

```bash
docker compose up -d
```

`-d` rend la main. Le nom du projet est celui du dossier. Pour en choisir un autre, ajoutez `-p nom` à **toutes** les commandes.

```bash
docker compose ps
```

```text
NAME                  IMAGE                                                                                   COMMAND                  SERVICE   CREATED                  STATUS                  PORTS
essai-pile-client-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              client    Less than a second ago   Up Less than a second
essai-pile-web-1      nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   web       Less than a second ago   Up Less than a second   127.0.0.1:8095->80/tcp
```

## 📞 4. Les services s'appellent par leur nom

```bash
docker compose exec client wget -qO- http://web
```

```text
<title>Welcome to nginx!</title>
```

`exec` lance une commande dans le service `client`. Le nom `web` suffit : inutile de connaître son adresse IP.

## 🌍 5. Depuis votre machine

```bash
curl -s http://127.0.0.1:8095
```

```text
<title>Welcome to nginx!</title>
```

Seul `web` publie un port. `client` n'est pas joignable de l'extérieur.

## 📜 6. Lire les journaux

```bash
docker compose logs --tail 2 web
```

```text
web-1  | 172.19.0.2 - - [09/Dec/2026:04:31:51 +0000] "GET / HTTP/1.1" 200 896 "-" "Wget" "-"
web-1  | 172.19.0.1 - - [09/Dec/2026:04:31:51 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/8.14.1" "-"
```

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-pile
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une application en deux services, à décrire entièrement.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-premiere-stack
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-premiere-stack
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-premiere-stack
```
