# Revenir à la version précédente, quand c'est possible

Remettre l'ancienne image est facile. Mais si la nouvelle a **changé la forme des données**, l'ancienne ne sait plus les lire.

Page associée : [Mettre à jour, et revenir en arrière sans perdre les données](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/mettre-a-jour-et-revenir-en-arriere/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-retour-arriere
```

Le lab prépare ses images et le dossier `/opt/lab-retour`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. La version 1 et ses données

```bash
mkdir essai-retour
cd essai-retour
```

Tout se passe dans un dossier d'essai.

`RELEASE` simule le numéro de version. Dans la réalité, c'est la ligne `image` qui change, avec son digest.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "1"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app sh -c 'echo format-1 > /data/format.txt; echo premiere-note > /data/notes.txt'
```

## ⬆️ 2. Mettre à jour

Version 2, compatible : elle ne change pas le format.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "2"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app sh -c 'echo note-de-la-v2 >> /data/notes.txt'
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
 Container essai-retour-app-1 Recreate
 Container essai-retour-app-1 Recreated
format-1
premiere-note
note-de-la-v2
```

Les notes sont conservées.

## ⬇️ 3. Revenir

On remet l'ancienne valeur dans le fichier.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    environment:
      RELEASE: "1"
    volumes:
      - etat:/data
volumes:
  etat:
```

```bash
docker compose up -d
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
 Container essai-retour-app-1 Recreate
 Container essai-retour-app-1 Recreated
format-1
premiere-note
note-de-la-v2
```

Retour réussi, sans rien perdre : le volume n'a pas bougé et le format est le même.

## 💾 4. Sauvegarder avant une migration

```bash
docker compose cp app:/data ./sauvegarde
ls sauvegarde
```

```text
 essai-retour-app-1 Copying essai-retour-app-1:/data to ./sauvegarde
 essai-retour-app-1 Copied essai-retour-app-1:/data to ./sauvegarde
format.txt
notes.txt
```

`cp` copie les données hors du conteneur. C'est la seule porte de sortie après une migration.

## 🧨 5. Une migration

```bash
docker compose exec app sh -c 'echo format-2 > /data/format.txt'
docker compose exec app cat /data/format.txt /data/notes.txt
```

```text
format-2
premiere-note
note-de-la-v2
```

Le format est passé à 2. Remettre la version 1 démarrerait le conteneur, mais elle ne saurait plus lire ses données. Lisez toujours la réponse de l'application, pas seulement l'état `Up`.

## 🧹 Nettoyage

```bash
docker compose down -v
cd
rm -r essai-retour
```

La stack, le volume et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : dire à partir de quel moment le retour n'est plus possible.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-retour-arriere
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-retour-arriere
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-retour-arriere
```
