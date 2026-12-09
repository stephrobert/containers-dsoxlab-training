# Pourquoi un conteneur met dix secondes à s'arrêter

Un conteneur qui met exactement dix secondes à s'arrêter est tué de force. Vous allez
le voir, puis corriger deux causes.

Page associée : [Cycle de vie, PID 1 et arrêt propre](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-signaux-et-pid-1
```

Vous êtes connecté à `docker.lab`. Pendant le cours, ne touchez pas à `fragile` ni à `/opt/lab-signaux` : c'est pour le challenge.

Les sorties viennent de Docker 29.9.2 sur Debian 13, le 8 décembre 2026. Vos
identifiants, dates et durées seront différents.

## 🐢 1. Un conteneur long à arrêter

Le premier processus d'un conteneur porte le numéro 1. `docker stop` lui envoie un
signal poli, `SIGTERM`, attend dix secondes, puis le tue.

```bash
docker run -d --name essai-sourd alpine:3.24 sleep 600
time docker stop essai-sourd
```

```text
essai-sourd
real    0m10.142s
```

```bash
docker inspect essai-sourd --format '{{.State.ExitCode}}'
```

```text
137
```

Dix secondes et le code `137` : le conteneur a été **tué**. En processus 1, `sleep`
ignore `SIGTERM`.

## 🧒 2. Ajouter un petit init

`--init` place en numéro 1 un programme qui transmet les signaux :

```bash
docker run -d --init --name essai-init alpine:3.24 sleep 600
docker top essai-init
```

```text
UID    PID    PPID   ...   CMD
root   1806   1779   ...   /sbin/docker-init -- sleep 600
root   1823   1806   ...   sleep 600
```

```bash
time docker stop essai-init
docker inspect essai-init --format '{{.State.ExitCode}}'
```

```text
essai-init
real    0m0.142s
143
```

L'arrêt est immédiat. `143` veut dire « terminé par `SIGTERM` ».

## 📜 3. Un script qui garde la place

Souvent, un script prépare des choses puis lance l'application.

```bash
mkdir ~/essai-signaux
cd ~/essai-signaux
```

```bash
nano demarrer.sh
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
#!/bin/sh
echo preparation
sleep 600
```

```bash
nano Dockerfile
```

Collez ces lignes, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X` :

```text
FROM alpine:3.24
COPY --chmod=755 demarrer.sh /demarrer.sh
ENTRYPOINT ["/demarrer.sh"]
```

```bash
docker build -t essai-script:1 .
docker run -d --name essai-un essai-script:1
docker exec essai-un ps
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 {demarrer.sh} /bin/sh /demarrer.sh
    7 root      0:00 sleep 600
    8 root      0:00 ps
```

Le numéro 1 est le **script**. Les signaux lui arrivent, pas à `sleep`.

## 🔁 4. Laisser la place avec `exec`

Dans `demarrer.sh`, remplacez la dernière ligne par `exec sleep 600`. `exec` remplace le
script par le programme, qui hérite du numéro 1.

```bash
nano demarrer.sh
docker build -t essai-script:2 .
docker run -d --name essai-deux essai-script:2
docker exec essai-deux ps
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 600
    7 root      0:00 ps
```

La préparation a toujours lieu, et l'application est le processus 1. Une application
qui sait traiter `SIGTERM` s'arrêtera alors proprement.

## 🧹 Nettoyage

```bash
docker rm -f essai-sourd essai-init essai-un essai-deux
docker rmi essai-script:1 essai-script:2
cd ~
rm -r ~/essai-signaux
```

## 🎯 Le challenge

À vous : une application qui devrait s'arrêter proprement ne le fait pas. Trouvez
pourquoi et corrigez son image.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-signaux-et-pid-1
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-signaux-et-pid-1
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-signaux-et-pid-1
```
