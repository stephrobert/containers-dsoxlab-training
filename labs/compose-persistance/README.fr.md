# Garder les données quand la stack est recréée

Un conteneur recréé repart de son image : ce qu'il avait écrit est perdu. Un **volume** est un espace à part, qui survit.

Page associée : [Persister les données d'une stack recréée](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/donnees-persistantes/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-persistance
```

Le lab prépare ses images et le dossier `/opt/lab-compose-persist`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📦 1. Déclarer un volume

```bash
mkdir essai-donnees
cd essai-donnees
```

Tout se passe dans un dossier d'essai.

Sous `volumes:` du service, `carnet:/data` monte le volume `carnet` sur `/data`. Le volume est aussi déclaré tout en bas. `user` lance le processus sans root.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    user: "30100:30100"
    command: sleep 600
    volumes:
      - carnet:/data
volumes:
  carnet:
```

```bash
docker compose up -d
```

## 🔒 2. Le volume appartient à root

```bash
docker compose exec app touch /data/note.txt
```

```text
touch: /data/note.txt: Permission denied
```

Un volume neuf appartient à root, donc l'utilisateur 30100 ne peut pas écrire.

## 🔑 3. Le préparer une fois

```bash
docker compose run --rm --user 0 app chown 30100:30100 /data
docker compose run --rm --user 0 app chmod 700 /data
```

`run --rm` lance un conteneur de passage avec le même volume. `--user 0` : en root, pour cette fois. `700` réserve le dossier à son propriétaire.

```bash
docker compose exec app ls -ld /data
```

```text
drwx------    2 30100    30100         4096 Dec  9 04:32 /data
```

## ♻️ 4. Écrire, détruire, retrouver

```bash
docker compose exec app sh -c 'echo important > /data/note.txt'
docker compose down
docker compose up -d
docker compose exec app cat /data/note.txt
```

```text
important
```

`down` a supprimé le conteneur, pas le volume.

## 💣 5. L'option qui efface tout

```bash
docker volume ls --filter name=essai
```

```text
DRIVER    VOLUME NAME
local     essai-donnees_carnet
```

`docker compose down -v` supprimerait ce volume et ses données. Le nettoyage ci-dessous le fait exprès.

## 🧹 Nettoyage

```bash
docker compose down -v
cd
rm -r essai-donnees
```

La stack, le volume et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : des données qui doivent survivre, lisibles par un seul utilisateur.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-persistance
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-persistance
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-persistance
```
