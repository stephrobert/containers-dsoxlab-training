# Des variantes, et des services à la demande

Un **profil** met un service de côté : il ne démarre que si on le demande.

Page associée : [Développement et déploiement : variantes explicites](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/variantes-de-deploiement/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-profils-et-variantes
```

Le lab prépare ses images et le dossier `/opt/lab-variantes`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. La base et la variante

```bash
mkdir essai-variantes
cd essai-variantes
```

Tout se passe dans un dossier d'essai.

La base ne publie aucun port.

```bash
nano compose.yaml
```

```yaml
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    environment:
      NIVEAU: base
```

La variante publie un port et ajoute un service `outil` sous le profil `entretien`. Elle ne répète pas l'image de `web`.

```bash
nano compose.recette.yaml
```

```yaml
services:
  web:
    ports:
      - "127.0.0.1:8103:80"
  outil:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    profiles: [entretien]
```

## 🔍 2. Lister les services

```bash
docker compose -f compose.yaml -f compose.recette.yaml config --services
```

```text
web
```

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien config --services
```

```text
outil
web
```

`outil` n'apparaît qu'avec son profil.

## 🚀 3. Démarrer sans le profil

```bash
docker compose -f compose.yaml -f compose.recette.yaml up -d
docker compose -f compose.yaml -f compose.recette.yaml ps
```

```text
NAME                    IMAGE                                                                                  COMMAND                  SERVICE   CREATED                  STATUS                  PORTS
essai-variantes-web-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb   "/docker-entrypoint.…"   web       Less than a second ago   Up Less than a second   127.0.0.1:8103->80/tcp
```

Seul `web` tourne.

## 🧰 4. Lancer l'outil quand il le faut

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien run --rm outil echo entretien-fait
```

```text
entretien-fait
```

`run --rm` lance le service une fois puis le supprime.

## 🔒 5. La base n'a pas changé

```bash
docker compose -f compose.yaml config
```

```text
name: essai-variantes
services:
  web:
    environment:
      NIVEAU: base
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    networks:
      default: null
networks:
  default:
    name: essai-variantes_default
```

Sans la variante : pas de port, pas d'outil.

## 🧹 Nettoyage

```bash
docker compose -f compose.yaml -f compose.recette.yaml --profile entretien down
cd
rm -r essai-variantes
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une recette et une production à partir d'un fichier intouchable.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-profils-et-variantes
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-profils-et-variantes
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-profils-et-variantes
```
