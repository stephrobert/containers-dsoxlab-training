# Limiter ce qu'un service peut consommer

Sans limite, un seul conteneur peut prendre toute la machine. Compose permet de fixer un plafond à chaque service.

Page associée : [Encadrer ressources et redémarrage d'une stack](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/ressources-et-redemarrage/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-ressources
```

Le lab prépare ses images et le dossier `/opt/lab-compose-resources`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Déclarer les limites

```bash
mkdir essai-limites
cd essai-limites
```

Tout se passe dans un dossier d'essai.

`mem_limit` plafonne la mémoire, `pids_limit` le nombre de processus, `cpus` le temps de processeur (0.5 = un demi-cœur). `restart` dit quand relancer le conteneur.

```bash
nano compose.yaml
```

```yaml
services:
  calcul:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
    mem_limit: 64m
    pids_limit: 20
    cpus: 0.5
    restart: unless-stopped
```

```bash
docker compose up -d
```

## 📊 2. Voir la limite de mémoire

```bash
docker stats --no-stream
```

```text
CONTAINER ID   NAME                     CPU %     MEM USAGE / LIMIT   MEM %     NET I/O      BLOCK I/O   PIDS
661301b064fd   essai-limites-calcul-1   0.00%     340KiB / 64MiB      0.52%     966B / 84B   0B / 0B     1
```

La colonne `MEM USAGE / LIMIT` montre le plafond. `--no-stream` affiche une fois et rend la main.

## 🐧 3. Ce que le noyau applique

```bash
docker compose exec calcul cat /sys/fs/cgroup/memory.max
docker compose exec calcul cat /sys/fs/cgroup/pids.max
docker compose exec calcul cat /sys/fs/cgroup/cpu.max
```

```text
67108864
20
50000 100000
```

La mémoire est en octets. `cpu.max` se lit « 50000 microsecondes de processeur sur 100000 ».

## 🐢 4. Voir le bridage

```bash
docker compose exec calcul sh -c 'timeout 3 sh -c "while :; do :; done"'
docker compose exec calcul cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 1618905
nr_throttled 30
throttled_usec 1494772
```

La boucle tourne trois secondes. `nr_throttled` compte les fois où le noyau a freiné le conteneur.

## ⚠️ 5. Changer sans passer par le fichier

```bash
docker update --memory 128m --memory-swap 128m essai-limites-calcul-1
docker compose up -d --force-recreate
docker compose exec calcul cat /sys/fs/cgroup/memory.max
```

```text
essai-limites-calcul-1
 Container essai-limites-calcul-1 Recreate
 Container essai-limites-calcul-1 Recreated
67108864
```

`docker update` est perdu à la recréation. La limite qui dure est celle du fichier.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-limites
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : deux services sans aucune limite, dont un très gourmand.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-ressources
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-ressources
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-ressources
```
