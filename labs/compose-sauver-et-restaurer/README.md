# Back up and restore a database

A backup is only worth something once you have restored it. Here we do both with PostgreSQL.

Related page: [Back up and restore an application](https://www.stephane-robert.info/en/docs/docker/back-up-and-restore-a-compose-application/).

## 🔧 Before you start

```bash
dsoxlab run compose-sauver-et-restaurer
```

The lab prepares its images and the `/opt/lab-sauver-restaurer` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🌱 1. A database with a table and a role

```bash
mkdir essai-sauvegarde
cd essai-sauvegarde
```

Everything happens in a practice folder.

A PostgreSQL database and its volume.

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

## 💾 2. Back up the database and the roles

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

`-Fc` produces the PostgreSQL restore format. `-T` keeps the terminal from damaging the file. **Roles** are not part of the database backup: a second file is needed.

## 🔎 3. Check the file can be read

```bash
docker compose exec -T base pg_restore --list < jardin.dump
```

```text
219; 1259 16385 TABLE public plantes postgres
3476; 0 0 ACL public TABLE plantes postgres
3469; 0 16385 TABLE DATA public plantes postgres
```

A truncated file would fail here or at restore time.

```bash
head -c 500 jardin.dump > coupe.dump
docker compose exec -T base pg_restore -f /dev/null < coupe.dump
```

```text
pg_restore: error: could not read from input file: end of file
```

`-f /dev/null` reads everything without restoring. This is what an incomplete backup gives.

## 💥 4. Lose everything

```bash
docker compose down -v
docker compose up -d
sleep 8
```

`-v` deletes the volume.

## ♻️ 5. Restore, roles first

```bash
docker compose exec -T base psql -U postgres -q < roles.sql
docker compose exec -T base pg_restore -U postgres -d jardin < jardin.dump
```

```text
ERROR:  role "postgres" already exists
```

The `role "postgres" already exists` error is expected. Grants need the role to exist first.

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

The data and the read grant are back.

## 📁 6. And the files of a volume

```bash
docker compose stop
docker run --rm -v essai-sauvegarde_donnees:/source:ro -v ~/essai-sauvegarde:/cible alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a tar czf /cible/volume.tar.gz -C /source .
ls -l volume.tar.gz
```

```text
-rw-r--r-- 1 root root 6933649 Dec  9 04:37 volume.tar.gz
```

Stop the database first: copying its files while it writes gives a useless copy. A throwaway container then reads the volume into an archive. To restore: `tar xzf` the other way, without `:ro`.

## 🧹 Clean up

```bash
docker compose down -v
cd
rm -rf essai-sauvegarde
```

The practice stack, volume and folder are gone.

## 🎯 The challenge

Your turn: a lost machine, nightly backups, and not all of them are good.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-sauver-et-restaurer
```

Connect again to work:

```bash
dsoxlab run compose-sauver-et-restaurer
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-sauver-et-restaurer
```
