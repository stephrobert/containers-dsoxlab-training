# La même application dans deux environnements

On garde un fichier commun, et un petit fichier par environnement qui ne contient que les différences.

Page associée : [Promouvoir le même artefact entre deux environnements](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/promouvoir-un-artefact/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-plusieurs-environnements
```

Le lab prépare ses images et le dossier `/opt/lab-compose-env`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Le fichier commun

```bash
mkdir essai-env
cd essai-env
```

Tout se passe dans un dossier d'essai.

Il dit ce qui ne change jamais : l'image.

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

## 🧩 2. Un fichier par environnement

Les différences du développement.

```bash
nano dev.yaml
```

```yaml
services:
  web:
    environment:
      NIVEAU: developpement
    mem_limit: 64m
    ports:
      - "127.0.0.1:8101:80"
```

Les différences de la production.

```bash
nano prod.yaml
```

```yaml
services:
  web:
    environment:
      NIVEAU: production
    mem_limit: 128m
    ports:
      - "127.0.0.1:8102:80"
```

## 🔍 3. Voir le résultat de la fusion

```bash
docker compose -f compose.yaml -f prod.yaml config
```

```text
name: essai-env
services:
  web:
    environment:
      NIVEAU: production
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    mem_limit: "134217728"
    networks:
      default: null
    ports:
      - mode: ingress
        host_ip: 127.0.0.1
        target: 80
        published: "8102"
        protocol: tcp
networks:
  default:
    name: essai-env_default
```

Les `-f` sont lus dans l'ordre : le second complète et remplace le premier.

## 🚀 4. Lancer les deux côte à côte

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml up -d
docker compose -p essai-prod -f compose.yaml -f prod.yaml up -d
docker compose ls
```

```text
NAME                STATUS              CONFIG FILES
essai-dev           running(1)          /home/ansible/essai-env/compose.yaml,/home/ansible/essai-env/dev.yaml
essai-prod          running(1)          /home/ansible/essai-env/compose.yaml,/home/ansible/essai-env/prod.yaml
```

`-p` donne un nom de projet différent : conteneurs et réseaux ne se mélangent pas.

## 🪪 5. Même image, réglages différents

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml exec web printenv NIVEAU
docker compose -p essai-prod -f compose.yaml -f prod.yaml exec web printenv NIVEAU
docker stats --no-stream
```

```text
developpement
production
CONTAINER ID   NAME               CPU %     MEM USAGE / LIMIT   MEM %     NET I/O         BLOCK I/O         PIDS
5f21408fc53d   essai-prod-web-1   0.00%     4.766MiB / 128MiB   3.72%     966B / 84B      0B / 8.19kB       5
af0f84edd8dd   essai-dev-web-1    0.00%     4.785MiB / 64MiB    7.48%     2.52kB / 126B   45.1kB / 12.3kB   5
```

La colonne `LIMIT` diffère aussi.

## 🧹 Nettoyage

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml down
docker compose -p essai-prod -f compose.yaml -f prod.yaml down
cd
rm -r essai-env
```

Les deux stacks et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : développement et production sur deux machines, avec la même image.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-plusieurs-environnements
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-plusieurs-environnements
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-plusieurs-environnements
```
