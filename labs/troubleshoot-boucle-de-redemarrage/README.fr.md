# Un conteneur qui redémarre sans fin

La politique de redémarrage relance un conteneur qui échoue. Elle rend la panne visible, elle n'en est pas la cause.

Page associée : [Lire un échec de démarrage Docker : codes et boucles](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/execution-depannage/).

## 🔧 Avant de commencer

```bash
dsoxlab run troubleshoot-boucle-de-redemarrage
```

Le lab prépare `appli-plafond`, `appli-sans-fin` et `appli-saine`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔁 1. Créer une boucle

```bash
docker run -d --name essai-boucle --restart always alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo reglage manquant; exit 1'
sleep 10
docker ps -a --filter name=essai-boucle
```

```text
851ef2f019f2...
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                         PORTS     NAMES
851ef2f019f2   alpine:3.24.3   "sh -c 'echo reglage…"   10 seconds ago   Restarting (1) 2 seconds ago             essai-boucle
```

`--restart always` relance après chaque sortie. L'état affiche `Restarting`, avec le dernier code entre parenthèses.

## 📜 2. Lire les journaux

```bash
docker logs essai-boucle
```

```text
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
```

Le message revient à chaque tentative. C'est lui qui dit quoi corriger.

## 🔢 3. Compter les tentatives

```bash
docker inspect essai-boucle
```

```text
        "Name": "/essai-boucle",
        "RestartCount": 7,
                "Name": "always",
                "MaximumRetryCount": 0
                    "Name": "overlayfs"
```

`RestartCount` compte les relances, `Name` sous `RestartPolicy` donne la politique.

## 🛑 4. Mettre un plafond

```bash
docker run -d --name essai-plafond --restart on-failure:3 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo reglage manquant; exit 1'
sleep 10
docker ps -a --filter name=essai-plafond
docker inspect essai-plafond
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                     PORTS     NAMES
233300ea94b8   alpine:3.24.3   "sh -c 'echo reglage…"   11 seconds ago   Exited (1) 8 seconds ago             essai-plafond
        "Name": "/essai-plafond",
        "RestartCount": 3,
                "MaximumRetryCount": 3
```

Après trois relances, Docker renonce : l'état reste `Exited`, et `RestartCount` ne bouge plus.

## 🩺 5. Corriger la cause

```bash
docker rm -f essai-boucle
docker run -d --name essai-boucle --restart always -e REGLAGE=ok alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'test -n "$REGLAGE" || exit 1; sleep 600'
sleep 3
docker ps --filter name=essai-boucle
```

```text
essai-boucle
c7335c29689f...
CONTAINER ID   IMAGE           COMMAND                   CREATED         STATUS         PORTS     NAMES
c7335c29689f   alpine:3.24.3   "sh -c 'test -n \"$RE…"   3 seconds ago   Up 3 seconds             essai-boucle
```

Une fois le réglage fourni, le conteneur tient. La politique n'a pas changé.

## ✏️ 6. Changer la politique sans recréer

```bash
docker update --restart no essai-boucle
docker inspect essai-boucle
```

```text
essai-boucle
                "Name": "no",
```

`docker update` modifie un conteneur existant.

## 🧹 Nettoyage

```bash
docker rm -f essai-boucle essai-plafond
```

Les conteneurs d'essai ont disparu.

## 🎯 Le challenge

À vous : un même défaut, trois comportements.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge troubleshoot-boucle-de-redemarrage
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run troubleshoot-boucle-de-redemarrage
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check troubleshoot-boucle-de-redemarrage
```
