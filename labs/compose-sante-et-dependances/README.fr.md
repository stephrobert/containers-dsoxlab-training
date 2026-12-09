# Attendre qu'un service soit prêt

Un conteneur démarré n'est pas forcément prêt à répondre. Une **sonde** le vérifie, et Compose peut attendre son feu vert.

Page associée : [Démarrage, disponibilité et santé](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sante-et-ordre-de-demarrage/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-sante-et-dependances
```

Le lab prépare ses images et le dossier `/opt/lab-compose-health`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Une sonde et une attente

```bash
mkdir essai-sante
cd essai-sante
```

Tout se passe dans un dossier d'essai.

Le serveur met cinq secondes à créer la page `/pret`. `test` est la sonde, `interval` son rythme, `retries` le nombre d'échecs tolérés, `start_period` le temps de grâce au démarrage. `service_healthy` fait attendre `appli`.

```bash
nano compose.yaml
```

```yaml
services:
  serveur:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    command: sh -c '(sleep 5; touch /usr/share/nginx/html/pret) & nginx -g "daemon off;"'
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/pret"]
      interval: 2s
      retries: 3
      start_period: 10s
  appli:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    depends_on:
      serveur:
        condition: service_healthy
```

## ⏳ 2. Démarrer

```bash
docker compose up -d
```

```text
 Container essai-sante-serveur-1 Waiting
 Container essai-sante-serveur-1 Healthy
```

Compose affiche `Waiting` puis `Healthy` avant de démarrer `appli`.

```bash
docker compose ps
```

```text
NAME                    IMAGE                                                                                   COMMAND                  SERVICE   CREATED         STATUS                   PORTS
essai-sante-appli-1     alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              appli     5 seconds ago   Up Less than a second
essai-sante-serveur-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   serveur   5 seconds ago   Up 5 seconds (healthy)   80/tcp
```

## 🔴 3. Le service n'est plus prêt

```bash
docker compose exec serveur rm /usr/share/nginx/html/pret
sleep 10
docker compose ps
```

```text
NAME                    IMAGE                                                                                   COMMAND                  SERVICE   CREATED          STATUS                      PORTS
essai-sante-appli-1     alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              appli     16 seconds ago   Up 10 seconds
essai-sante-serveur-1   nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb    "/docker-entrypoint.…"   serveur   16 seconds ago   Up 15 seconds (unhealthy)   80/tcp
```

`serveur` passe `unhealthy`. `appli` continue de tourner : l'attente ne vaut qu'au démarrage.

## 📋 4. Comprendre l'échec

```bash
docker compose exec serveur curl -sS -f http://localhost/pret
```

```text
curl: (22) The requested URL returned error: 404
```

Jouer la sonde à la main montre pourquoi elle échoue.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-sante
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une application qui démarre avant que son service soit prêt.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-sante-et-dependances
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-sante-et-dependances
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-sante-et-dependances
```
