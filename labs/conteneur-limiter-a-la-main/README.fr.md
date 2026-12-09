# Limiter un conteneur avec les cgroups

Un **cgroup** est un groupe de processus auquel le noyau applique des plafonds : mémoire, nombre de tâches, CPU. On le crée avec `mkdir` et on le règle en écrivant dans des fichiers.

Page associée : [Limiter un conteneur : cgroups v2 et capabilities](https://www.stephane-robert.info/docs/conteneurisation/limiter-un-conteneur/).

## 🔧 Avant de commencer

```bash
dsoxlab run conteneur-limiter-a-la-main
```

Vous travaillez sur `oci.lab`, une Debian 13 sans moteur de conteneurs. Le lab prépare `/srv/quai` pour le challenge : **n'y touchez pas pendant le cours**. Ici, tout se fait dans des dossiers et des objets `essai-*`.

Sorties relevées sur une Debian 13 (noyau 6.12), le 9 décembre 2026. Les numéros de processus et les durées seront différents chez vous.

## 🔎 1. Où vit votre shell

```bash
cat /proc/self/cgroup
```

```text
0::/user.slice/user-1001.slice/session-145.scope
```

Tout processus est déjà dans un cgroup. Ici, systemd a rangé votre session dans `user.slice`.

```bash
cat /sys/fs/cgroup/cgroup.subtree_control
```

```text
cpuset cpu io memory hugetlb pids rdma misc
```

Les contrôleurs que la racine transmet à ses groupes. Nous utiliserons `cpu`, `memory` et `pids`.

## 📁 2. Créer un cgroup et plafonner les tâches

```bash
sudo mkdir /sys/fs/cgroup/essai-a
ls /sys/fs/cgroup/essai-a | grep -E '^(memory.max|pids.max|cpu.max)$'
```

```text
cpu.max
memory.max
pids.max
```

Le dossier se remplit tout seul de fichiers de réglage : un par plafond.

```bash
echo 5 | sudo tee /sys/fs/cgroup/essai-a/pids.max
cat /sys/fs/cgroup/essai-a/pids.max
```

```text
5
5
```

`pids.max` : pas plus de 5 processus dans ce groupe. `sudo tee` écrit dans un fichier que seul root peut modifier.

## 🚚 3. Mettre un processus dans le groupe

```bash
sleep 600 > /dev/null 2>&1 &
echo $! | sudo tee /sys/fs/cgroup/essai-a/cgroup.procs
```

```text
48166
```

`$!` est le numéro du dernier processus lancé en arrière-plan. L'écrire dans `cgroup.procs` le fait entrer dans le groupe.

```bash
cat /proc/$!/cgroup
cat /sys/fs/cgroup/essai-a/pids.current
```

```text
0::/essai-a
1
```

Le processus est maintenant dans `/essai-a`, et le groupe en compte un.

## 💥 4. Tout arrêter d'un seul geste

```bash
echo 1 | sudo tee /sys/fs/cgroup/essai-a/cgroup.kill
sleep 1
cat /sys/fs/cgroup/essai-a/cgroup.procs
```

```text
1
```

Écrire `1` dans `cgroup.kill` tue tous les processus du groupe, sans les chercher un par un. Le groupe est vide ensuite.

## 🧠 5. Plafonner la mémoire

```bash
sudo mkdir /sys/fs/cgroup/essai-b
echo 20M | sudo tee /sys/fs/cgroup/essai-b/memory.max
echo 0 | sudo tee /sys/fs/cgroup/essai-b/memory.swap.max
```

```text
20M
0
```

20 Mo de mémoire, et `0` de swap : le groupe ne peut pas déborder sur le disque.

```bash
sudo sh -c 'echo $$ > /sys/fs/cgroup/essai-b/cgroup.procs; exec tail /dev/zero'
echo "code : $?"
```

```text
code : 137
```

Le shell s'inscrit d'abord dans le groupe, puis devient `tail`, qui avale la mémoire sans fin. Le noyau le tue : code `137`.

```bash
grep oom_kill /sys/fs/cgroup/essai-b/memory.events
```

```text
oom_kill 1
```

`oom_kill 1` : le noyau a tué un processus de ce groupe. C'est la trace à lire après coup.

## ⏱️ 6. Plafonner le CPU

```bash
sudo mkdir /sys/fs/cgroup/essai-c
echo "30000 100000" | sudo tee /sys/fs/cgroup/essai-c/cpu.max
```

```text
30000 100000
```

Deux nombres : 30 000 µs de CPU toutes les 100 000 µs, soit 30 % d'un cœur.

```bash
sudo sh -c 'echo $$ > /sys/fs/cgroup/essai-c/cgroup.procs; exec timeout 3 yes > /dev/null'
grep -E 'usage_usec|nr_throttled' /sys/fs/cgroup/essai-c/cpu.stat
```

```text
usage_usec 933086
nr_throttled 31
```

`yes` essaie d'occuper un cœur entier pendant 3 secondes. `usage_usec` montre ce qu'il a pu consommer : environ 30 % de 3 secondes, soit 900 000 µs.

## 🔒 7. Retirer un pouvoir à root

```bash
sudo unshare --uts hostname essai-nom
echo "code : $?"
```

```text
code : 0
```

`unshare --uts` donne au programme son propre nom de machine : le vrai n'est pas touché. Root a le pouvoir `CAP_SYS_ADMIN`, donc le changement réussit (code `0`).

```bash
sudo unshare --uts setpriv --bounding-set=-sys_admin hostname essai-nom
echo "code : $?"
```

```text
hostname: you must be root to change the host name
code : 1
```

`setpriv --bounding-set=-sys_admin` retire ce pouvoir avant de lancer `hostname`. Même root ne peut plus changer le nom.

## 🧹 Nettoyage

```bash
sudo rmdir /sys/fs/cgroup/essai-a /sys/fs/cgroup/essai-b /sys/fs/cgroup/essai-c
```

Les trois cgroups d'essai ont disparu (`rmdir` ne retire qu'un groupe vide).

## 🎯 Le challenge

À vous : contenir un conteneur lancé à la main, avec ses plafonds, sans le moindre moteur.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge conteneur-limiter-a-la-main
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run conteneur-limiter-a-la-main
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check conteneur-limiter-a-la-main
```
