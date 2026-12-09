# Qui remplace les variables, et quand

Dans un `compose.yaml`, `${NOM}` est remplacé par **Compose** avant de créer le conteneur. Les variables **du conteneur** sont une autre chose.

Page associée : [Interpolation et fichiers d'environnement](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/variables-et-environnements/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-resolution-des-variables
```

Le lab prépare ses images et le dossier `/opt/lab-compose-vars`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📄 1. Trois fichiers de variables

```bash
mkdir essai-variables
cd essai-variables
```

Tout se passe dans un dossier d'essai.

```bash
echo 'IMAGE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a' > livraison.env
echo 'VERSION=2.0' >> livraison.env
echo 'VERSION=0.0-defaut' > .env
echo 'COULEUR=bleu' > runtime.env
echo 'MODE=ancien' >> runtime.env
```

`.env` est lu tout seul par Compose. `livraison.env` ne l'est que si on le demande. `runtime.env` sera donné au conteneur.

## 📝 2. Le fichier Compose

`env_file` donne tout un fichier au conteneur. `environment` ajoute ou **remplace** des variables. `$$` laisse un `$` au shell du conteneur : avec un seul, Compose le remplacerait lui-même.

```bash
nano compose.yaml
```

```yaml
services:
  app:
    image: ${IMAGE}
    env_file:
      - runtime.env
    environment:
      MODE: essai
      VERSION: ${VERSION}
    command: sh -c 'echo "$$MODE $$VERSION $$COULEUR" > /tmp/bilan && sleep 600'
```

## 🪤 3. Sans préciser le fichier

```bash
docker compose config
```

```text
time="2026-12-09T04:32:02Z" level=warning msg="The \"IMAGE\" variable is not set. Defaulting to a blank string."
service "app" has neither an image nor a build context specified: invalid compose project
```

Compose n'a lu que `.env`, qui ne contient pas `IMAGE` : il refuse. `config` montre le résultat final sans rien démarrer.

## 🎯 4. Avec le bon fichier

```bash
docker compose --env-file livraison.env config
```

```text
name: essai-variables
services:
  app:
    command:
      - sh
      - -c
      - echo "$$MODE $$VERSION $$COULEUR" > /tmp/bilan && sleep 600
    environment:
      COULEUR: bleu
      MODE: essai
      VERSION: "2.0"
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    networks:
      default: null
networks:
  default:
    name: essai-variables_default
```

`--env-file` remplace `.env`. Notez que `MODE: essai` l'emporte sur `MODE=ancien`.

## ▶️ 5. Démarrer et lire

```bash
docker compose --env-file livraison.env up -d
sleep 1
docker compose --env-file livraison.env exec app cat /tmp/bilan
```

```text
essai 2.0 bleu
```

Les trois valeurs sont arrivées dans le conteneur.

## 🧹 Nettoyage

```bash
docker compose --env-file livraison.env down
cd
rm -r essai-variables
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une stack qui prend les mauvaises valeurs.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-resolution-des-variables
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-resolution-des-variables
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-resolution-des-variables
```
