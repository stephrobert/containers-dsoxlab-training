# Jouer une tâche avant de démarrer l'application

Une **migration** prépare la base de données. Elle doit se terminer avec succès avant que l'application démarre.

Page associée : [Démarrage, disponibilité et santé](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sante-et-ordre-de-demarrage/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-tache-de-migration
```

Le lab prépare ses images et le dossier `/opt/lab-compose-migrate`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Deux services, dont un ponctuel

```bash
mkdir essai-tache
cd essai-tache
```

Tout se passe dans un dossier d'essai.

`preparer` fait son travail et s'arrête. `restart: "no"` interdit de le relancer. `service_completed_successfully` : `app` attend qu'il ait fini avec le code 0.

```bash
nano compose.yaml
```

```yaml
services:
  preparer:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'mkdir -p /data/v1 && echo pret'
    restart: "no"
    volumes:
      - base:/data
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    volumes:
      - base:/data
    depends_on:
      preparer:
        condition: service_completed_successfully
volumes:
  base:
```

## 🚀 2. Démarrer

```bash
docker compose up -d
docker compose ps -a
```

```text
 Container essai-tache-preparer-1 Waiting
 Container essai-tache-preparer-1 Exited
NAME                     IMAGE                                                                                   COMMAND                  SERVICE    CREATED        STATUS                              PORTS
essai-tache-app-1        alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"              app        1 second ago   Up Less than a second
essai-tache-preparer-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sh -c 'mkdir -p /da…"   preparer   1 second ago   Exited (0) Less than a second ago
```

`preparer` est `Exited (0)`, `app` est `Up`. `-a` montre aussi les services arrêtés.

## 🔁 3. La rejouer sans dégât

```bash
docker compose run --rm --no-deps preparer
docker compose exec app ls /data
```

```text
pret
v1
```

`--no-deps` ne démarre que ce service. `mkdir -p` ne se plaint pas si le dossier existe : la tâche peut être rejouée.

## 💥 4. Quand la tâche échoue

```bash
docker compose down
```

On provoque un échec.

```bash
nano compose.yaml
```

```yaml
services:
  preparer:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sh -c 'exit 42'
    restart: "no"
    volumes:
      - base:/data
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    volumes:
      - base:/data
    depends_on:
      preparer:
        condition: service_completed_successfully
volumes:
  base:
```

```bash
docker compose up -d
```

```text
 Container essai-tache-preparer-1 Waiting
 Container essai-tache-preparer-1 Error service "preparer" didn't complete successfully: exit 42
service "preparer" didn't complete successfully: exit 42
```

Compose annonce l'échec.

```bash
docker compose ps -a
```

```text
NAME                     IMAGE                                                                                   COMMAND             SERVICE    CREATED        STATUS                               PORTS
essai-tache-app-1        alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sleep 600"         app        1 second ago   Created
essai-tache-preparer-1   alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a   "sh -c 'exit 42'"   preparer   1 second ago   Exited (42) Less than a second ago
```

`app` n'a pas démarré.

## 🧹 Nettoyage

```bash
docker compose down -v
cd
rm -r essai-tache
```

La stack, le volume et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une application qui refuse de démarrer tant que sa base n'est pas prête.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-tache-de-migration
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-tache-de-migration
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-tache-de-migration
```
