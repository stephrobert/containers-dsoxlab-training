# Qui lance et qui surveille un conteneur

Entre le moteur et le conteneur, il y a un **runtime** qui le démarre, et un processus **moniteur** (conmon chez Podman, un *shim* chez containerd) qui le surveille ensuite. On peut les retrouver avec `ps`.

Page associée : [Runtime, moteur, orchestrateur](https://www.stephane-robert.info/docs/conteneurisation/runtime-moteur-orchestrateur/).

## 🔧 Avant de commencer

```bash
dsoxlab run runtime-qui-appelle-qui
```

Vous travaillez sur `oci.lab`, une Debian 13 sans moteur de conteneurs. Le lab prépare `/srv/reponses` pour le challenge : **n'y touchez pas pendant le cours**. Ici, tout se fait dans des dossiers et des objets `essai-*`.

Sorties relevées avec Podman 5.4.2, conmon 2.1.12, crun 1.21, runc 1.5.2 et containerd 2.4.2 sur une Debian 13, le 9 décembre 2026. Les numéros de processus seront différents chez vous.

## 🐙 1. Un conteneur Podman, runtime au choix

```bash
sudo podman run -d --name essai-pod --runtime runc docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
```

```text
212bd12f8c6e...
```

`--runtime runc` demande à Podman de confier le conteneur à `runc`. Sans cette option, Podman utilise `crun`.

```bash
sudo podman inspect essai-pod | jq '.[0].OCIRuntime, .[0].State.Pid, .[0].State.ConmonPid'
```

```text
"runc"
48457
48443
```

Podman dit lui-même le runtime, le processus du conteneur (`Pid`) et celui de son moniteur (`ConmonPid`).

## 👀 2. Retrouver le moniteur avec ps

```bash
P=$(sudo podman inspect essai-pod | jq '.[0].State.Pid')
M=$(ps -o ppid= -p $P)
ps -o pid,comm -p $M
```

```text
    PID COMMAND
  48443 conmon
```

Le parent d'un conteneur est son moniteur. `ps -o ppid= -p $P` donne le numéro du parent du processus `$P`.

```bash
ps -o args= -p $M | grep -o -e '-r /usr/bin/[a-z]*'
```

```text
-r /usr/bin/runc
```

La ligne de commande du moniteur nomme le runtime qu'il utilise : `-r /usr/bin/runc`.

## 📦 3. Un conteneur containerd, dans un namespace

```bash
sudo ctr -n essai images pull docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a > /dev/null 2>&1
sudo ctr -n essai run -d docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a essai-tache sleep 600
sudo ctr -n essai tasks ls
```

```text
TASK           PID      STATUS
essai-tache    48556    RUNNING
```

`ctr` est l'outil de containerd. `-n essai` désigne un **namespace** : un espace de noms propre à containerd, qui sépare images et tâches.

```bash
sudo ctr tasks ls
```

```text
TASK    PID    STATUS
```

Sans `-n`, `ctr` lit le namespace `default` : il est vide. C'est la raison pour laquelle une tâche paraît « absente ».

## 🛡️ 4. Retrouver le shim

```bash
T=$(sudo ctr -n essai tasks ls | awk '/essai-tache/ {print $2}')
S=$(ps -o ppid= -p $T)
ps -o pid,comm -p $S
```

```text
    PID COMMAND
  48532 containerd-shim
```

Même méthode : le parent de la tâche est le shim de containerd.

```bash
ps -o args= -p $S | grep -o -e '-namespace [a-z]*'
```

```text
-namespace essai
```

Le shim porte le namespace dans sa ligne de commande.

## 🧹 Nettoyage

```bash
sudo ctr -n essai tasks kill -s KILL essai-tache
sleep 1
sudo ctr -n essai tasks delete essai-tache
sudo ctr -n essai containers delete essai-tache
sudo ctr -n essai images rm docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
sudo podman rm -f essai-pod
sudo podman rmi docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
```

Les conteneurs et les images d'essai ont disparu.

## 🎯 Le challenge

À vous : un conteneur par moteur, le runtime imposé, et le numéro du moniteur de chacun.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge runtime-qui-appelle-qui
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run runtime-qui-appelle-qui
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check runtime-qui-appelle-qui
```
