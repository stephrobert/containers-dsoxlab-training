# Séparer les services avec des réseaux

Deux conteneurs ne se parlent que s'ils partagent un réseau. On s'en sert pour n'ouvrir que les chemins utiles.

Page associée : [Organiser les réseaux d'une stack](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/reseaux/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-isolation-reseau
```

Le lab prépare ses images et le dossier `/opt/lab-compose-net`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗺️ 1. Un service au milieu, deux de côté

```bash
mkdir essai-reseaux
cd essai-reseaux
```

Tout se passe dans un dossier d'essai.

`accueil` est sur trois réseaux. `caisse` et `depot` n'en ont qu'un chacun. `internal: true` fait un réseau sans sortie vers l'extérieur.

```bash
nano compose.yaml
```

```yaml
services:
  accueil:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    ports:
      - "127.0.0.1:8096:80"
    networks: [devant, cote-caisse, cote-depot]
  caisse:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks: [cote-caisse]
  depot:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks: [cote-depot]
networks:
  devant:
  cote-caisse:
    internal: true
  cote-depot:
    internal: true
```

```bash
docker compose up -d
```

## ✅ 2. L'accueil joint les deux

```bash
docker compose exec accueil curl -sS -m 3 http://caisse
```

```text
<title>Welcome to nginx!</title>
```

```bash
docker compose exec accueil curl -sS -m 3 http://depot
```

```text
<title>Welcome to nginx!</title>
```

`-m 3` abandonne après trois secondes.

## 🚫 3. Les deux côtés ne se voient pas

```bash
docker compose exec caisse curl -sS -m 3 http://depot
```

```text
curl: (6) Could not resolve host: depot
```

Le nom `depot` n'existe même pas pour `caisse`.

## 🌍 4. Pas de sortie depuis un réseau interne

```bash
docker compose exec caisse curl -sS -m 3 http://1.1.1.1
```

```text
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Could not connect to server
```

`caisse` ne joint pas Internet.

## 🔌 5. Le port publié

```bash
docker compose ps
```

```text
NAME                      IMAGE                                                                                  COMMAND                  SERVICE   CREATED        STATUS                  PORTS
essai-reseaux-accueil-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   accueil   1 second ago   Up Less than a second   127.0.0.1:8096->80/tcp
essai-reseaux-caisse-1    nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   caisse    1 second ago   Up Less than a second   80/tcp
essai-reseaux-depot-1     nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   depot     1 second ago   Up Less than a second   80/tcp
```

Seul `accueil` a une adresse `127.0.0.1:8096`. Il lui faut un réseau non interne (`devant`) pour que le port soit publié.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-reseaux
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : trois services, dont deux ne doivent jamais se parler.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-isolation-reseau
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-isolation-reseau
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-isolation-reseau
```
