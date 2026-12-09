# Sauvegarder et restaurer une base

Une sauvegarde ne vaut que si on a réussi à la restaurer. On fait ici les deux avec PostgreSQL.

Page associée : [Sauvegarder et restaurer une application](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sauvegarder-et-restaurer/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-sauver-et-restaurer
```

Le lab prépare ses images et le dossier `/opt/lab-sauver-restaurer`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🌱 1. Une base avec un tableau et un rôle

```bash
mkdir essai-sauvegarde
cd essai-sauvegarde
```

Tout se passe dans un dossier d'essai.

Une base PostgreSQL et son volume.

```bash
nano compose.yaml
```

```yaml
services:
  base:
    image: postgres:18.6-alpine3.24@sha256:10a5c69a83035ab5239f5620d708520e8b28f5aa1f2b20143e6024532edadfb5
    environment:
      POSTGRES_PASSWORD: essai
      POSTGRES_DB: jardin
    volumes:
      - donnees:/var/lib/postgresql
volumes:
  donnees:
```

```bash
docker compose up -d
sleep 8
```

```bash
docker compose exec base psql -U postgres -d jardin -c "CREATE TABLE plantes (nom text); INSERT INTO plantes VALUES ('sauge'), ('menthe');"
docker compose exec base psql -U postgres -d jardin -c "CREATE ROLE visiteur; GRANT SELECT ON plantes TO visiteur;"
```

```text
CREATE TABLE
INSERT 0 2
CREATE ROLE
GRANT
```

## 💾 2. Sauvegarder la base et les rôles

```bash
docker compose exec -T base pg_dump -U postgres -Fc jardin > jardin.dump
docker compose exec -T base pg_dumpall -U postgres --roles-only > roles.sql
ls -l
```

```text
total 12
-rw-rw-r-- 1 ansible ansible  269 Dec  9 04:37 compose.yaml
-rw-rw-r-- 1 ansible ansible 1455 Dec  9 04:37 jardin.dump
-rw-rw-r-- 1 ansible ansible  795 Dec  9 04:37 roles.sql
```

`-Fc` produit le format de restauration de PostgreSQL. `-T` évite que le terminal abîme le fichier. Les **rôles** ne sont pas dans la sauvegarde de la base : il faut un second fichier.

## 🔎 3. Vérifier que le fichier se relit

```bash
docker compose exec -T base pg_restore --list < jardin.dump
```

```text
219; 1259 16385 TABLE public plantes postgres
3476; 0 0 ACL public TABLE plantes postgres
3469; 0 16385 TABLE DATA public plantes postgres
```

Un fichier coupé provoquerait une erreur ici ou à la restauration.

```bash
head -c 500 jardin.dump > coupe.dump
docker compose exec -T base pg_restore -f /dev/null < coupe.dump
```

```text
pg_restore: error: could not read from input file: end of file
```

`-f /dev/null` relit tout sans rien restaurer. Voici ce que donne une sauvegarde incomplète.

## 💥 4. Tout perdre

```bash
docker compose down -v
docker compose up -d
sleep 8
```

`-v` supprime le volume.

## ♻️ 5. Restaurer, rôles d'abord

```bash
docker compose exec -T base psql -U postgres -q < roles.sql
docker compose exec -T base pg_restore -U postgres -d jardin < jardin.dump
```

```text
ERROR:  role "postgres" already exists
```

L'erreur `role "postgres" already exists` est normale. Les droits ont besoin que le rôle existe déjà.

```bash
docker compose exec base psql -U postgres -d jardin -c "SET ROLE visiteur; SELECT * FROM plantes;"
```

```text
SET
  nom
--------
 sauge
 menthe
(2 rows)
```

Les données et le droit de lecture sont revenus.

## 📁 6. Et les fichiers d'un volume

```bash
docker compose stop
docker run --rm -v essai-sauvegarde_donnees:/source:ro -v ~/essai-sauvegarde:/cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a tar czf /cible/volume.tar.gz -C /source .
ls -l volume.tar.gz
```

```text
-rw-r--r-- 1 root root 6933649 Dec  9 04:37 volume.tar.gz
```

On arrête d’abord la base : copier ses fichiers pendant qu’elle écrit donne une copie inutilisable. Un conteneur de passage lit ensuite le volume et en fait une archive. Pour la restaurer : `tar xzf` dans l'autre sens, sans `:ro`.

## 🧹 Nettoyage

```bash
docker compose down -v
cd
rm -rf essai-sauvegarde
```

La stack, le volume et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une machine perdue, des sauvegardes de nuit, et toutes ne sont pas bonnes.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-sauver-et-restaurer
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-sauver-et-restaurer
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-sauver-et-restaurer
```
