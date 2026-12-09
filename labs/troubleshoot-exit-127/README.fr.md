# Lire le code de sortie

Quand un conteneur ne démarre pas et que ses journaux sont vides, le code de sortie et la fiche disent quoi chercher.

Page associée : [Lire un échec de démarrage Docker : codes et boucles](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/execution-depannage/).

## 🔧 Avant de commencer

```bash
dsoxlab run troubleshoot-exit-127
```

Le lab prépare les conteneurs arrêtés `panne-a`, `panne-b` et `panne-c`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔤 1. Une commande qui n'existe pas

```bash
docker run --name essai-inconnue alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a slep 5
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "slep": executable file not found in $PATH

Run 'docker run --help' for more information
```

Le nom est mal écrit.

```bash
docker ps -a --filter name=essai-inconnue
docker logs essai-inconnue
```

```text
CONTAINER ID   IMAGE           COMMAND    CREATED                  STATUS    PORTS     NAMES
2353b60c06d3   alpine:3.24.3   "slep 5"   Less than a second ago   Created             essai-inconnue
```

L'état est `Created` : le conteneur n'a jamais démarré, donc il n'a rien écrit.

## 🗂️ 2. Le diagnostic est dans la fiche

```bash
docker inspect essai-inconnue
```

```text
            "ExitCode": 127,
            "Error": "failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: \"slep\": executable file not found in $PATH",
```

Les lignes `ExitCode` et `Error` donnent la réponse. `127` : commande introuvable.

## 🔒 3. Un fichier qu'on ne peut pas exécuter

Créez ce petit script. La première ligne dit quel programme doit le lire.

```bash
nano essai-script.sh
```

```sh
#!/bin/sh
echo salut
```

```bash
docker run --name essai-droits -v "$PWD/essai-script.sh:/script.sh" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "/script.sh": permission denied

Run 'docker run --help' for more information
```

Le fichier existe, mais n'a pas le droit d'exécution. Le code est alors `126`.

```bash
docker inspect essai-droits
```

```text
            "ExitCode": 126,
```

## 🔧 4. Corriger

```bash
chmod +x essai-script.sh
docker run --rm -v "$PWD/essai-script.sh:/script.sh" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
salut
```

`chmod +x` donne le droit d'exécution.

## 📣 5. Une commande qui s'exécute et échoue

```bash
docker run --name essai-echec alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /absent
docker ps -a --filter name=essai-echec
docker logs essai-echec
```

```text
ls: /absent: No such file or directory
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                              PORTS     NAMES
6e9791a65efa   alpine:3.24.3   "ls /absent"   Less than a second ago   Exited (1) Less than a second ago             essai-echec
ls: /absent: No such file or directory
```

Ici le programme a démarré : l'état est `Exited`, et les journaux expliquent. Son code vient du programme lui-même.

## 🧹 Nettoyage

```bash
docker rm essai-inconnue essai-droits essai-echec
rm essai-script.sh
```

Les conteneurs et le script d'essai ont disparu.

## 🎯 Le challenge

À vous : trois conteneurs ont échoué pour trois raisons.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge troubleshoot-exit-127
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run troubleshoot-exit-127
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check troubleshoot-exit-127
```
