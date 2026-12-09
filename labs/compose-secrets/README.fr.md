# Donner un secret à un service

Un mot de passe dans une variable d'environnement se lit facilement. Un **secret** Compose est un fichier que seul le service désigné reçoit.

Page associée : [Injecter les secrets, et connaître leurs limites](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/secrets/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-secrets
```

Le lab prépare ses images et le dossier `/opt/lab-compose-secret`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗝️ 1. Deux versions d'une clé

```bash
mkdir essai-secrets
cd essai-secrets
```

Tout se passe dans un dossier d'essai.

```bash
mkdir coffre
echo cle-ancienne > coffre/v1.txt
echo cle-nouvelle > coffre/v2.txt
```

## 📝 2. Déclarer le secret

En bas, `secrets` dit où est le fichier. Dans le service, `source` choisit le secret et `target` son nom dans `/run/secrets/`.

```bash
nano compose.yaml
```

```yaml
services:
  agent:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    secrets:
      - source: jeton
        target: cle
secrets:
  jeton:
    file: ./coffre/v1.txt
```

```bash
docker compose up -d
docker compose exec agent cat /run/secrets/cle
```

```text
cle-ancienne
```

## 🔍 3. Il n'est pas dans les variables

```bash
docker compose exec agent env
```

```text
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
HOSTNAME=556a8ef543cf
HOME=/root
```

Aucune trace de la clé.

## ✋ 4. Lecture seule ?

```bash
docker compose exec agent sh -c 'echo autre > /run/secrets/cle'
```

```text
sh: can't create /run/secrets/cle: Read-only file system
```

Le fichier est monté en lecture seule.

## 🔄 5. Changer de clé

On ne modifie pas l'ancien fichier : on désigne le nouveau. L'ancien reste pour revenir en arrière.

```bash
nano compose.yaml
```

```yaml
services:
  agent:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    secrets:
      - source: jeton
        target: cle
secrets:
  jeton:
    file: ./coffre/v2.txt
```

```bash
docker compose up -d
docker compose exec agent cat /run/secrets/cle
```

```text
 Container essai-secrets-agent-1 Running
cle-ancienne
```

Piège : `up -d` ne voit pas qu'on a changé de fichier. Le conteneur tourne toujours (`Running`) avec l'ancienne clé.

```bash
docker compose up -d --force-recreate
docker compose exec agent cat /run/secrets/cle
```

```text
 Container essai-secrets-agent-1 Recreate
 Container essai-secrets-agent-1 Recreated
cle-nouvelle
```

`--force-recreate` recrée le conteneur, qui lit la nouvelle clé.

## ⚠️ 6. La limite

```bash
ls -l coffre
```

```text
total 8
-rw-rw-r-- 1 ansible ansible 13 Dec  9 04:32 v1.txt
-rw-rw-r-- 1 ansible ansible 13 Dec  9 04:32 v2.txt
```

La clé reste en clair sur la machine. Protégez ce dossier, et ne le mettez jamais dans Git.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-secrets
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : deux services, chacun avec sa clé.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-secrets
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-secrets
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-secrets
```
