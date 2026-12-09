# Suivre une requête et trouver le service saturé

Deux réflexes : un même **identifiant de requête** dans tous les journaux, et la lecture du **bridage processeur** de chaque conteneur.

Page associée : [Lire les journaux et attribuer une saturation](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/journaux-et-saturation/).

## 🔧 Avant de commencer

```bash
dsoxlab run compose-correlation-et-saturation
```

Le lab prépare ses images et le dossier `/opt/dsoxlab-compose-correlation-et-saturation`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Deux services qui écrivent dans leur journal

```bash
mkdir essai-journaux
cd essai-journaux
```

Tout se passe dans un dossier d'essai.

Chaque service écrit une ligne au format JSON. La passerelle y met par erreur un mot de passe. `cpus` donne un quota à chacun.

```bash
nano compose.yaml
```

```yaml
services:
  passerelle:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 1
    command: sh -c 'echo "{\"composant\":\"passerelle\",\"request_id\":\"abc-123\",\"mot_de_passe\":\"secret-123\"}"; sleep 600'
  calculateur:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 0.25
    command: sh -c 'echo "{\"composant\":\"calculateur\",\"request_id\":\"abc-123\"}"; sleep 600'
```

```bash
docker compose up -d
sleep 1
docker compose logs
```

```text
calculateur-1  | {"composant":"calculateur","request_id":"abc-123"}
passerelle-1   | {"composant":"passerelle","request_id":"abc-123","mot_de_passe":"secret-123"}
```

## 🔗 2. Retrouver une requête

```bash
docker compose logs | grep abc-123
```

```text
passerelle-1  | {"composant":"passerelle","request_id":"abc-123","mot_de_passe":"secret-123"}
calculateur-1  | {"composant":"calculateur","request_id":"abc-123"}
```

`grep` garde les lignes qui contiennent l'identifiant. La requête a traversé les deux services.

## 🙊 3. Retirer le secret du journal

On n'écrit que les champs utiles.

```bash
nano compose.yaml
```

```yaml
services:
  passerelle:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 1
    command: sh -c 'echo "{\"composant\":\"passerelle\",\"request_id\":\"abc-123\"}"; sleep 600'
  calculateur:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    cpus: 0.25
    command: sh -c 'echo "{\"composant\":\"calculateur\",\"request_id\":\"abc-123\"}"; sleep 600'
```

```bash
docker compose up -d
sleep 1
docker compose logs | grep -c secret-123
```

```text
 Container essai-journaux-calculateur-1 Running
 Container essai-journaux-passerelle-1 Recreate
 Container essai-journaux-passerelle-1 Recreated
0
```

`0` ligne : le conteneur recréé repart avec un journal neuf.

## 🔥 4. Charger les deux services

```bash
docker compose exec passerelle sh -c 'timeout 3 sh -c "while :; do :; done"'
docker compose exec calculateur sh -c 'timeout 3 sh -c "while :; do :; done"'
```

Chacun calcule en boucle pendant trois secondes.

## 🌡️ 5. Lire qui a été freiné

```bash
docker compose exec passerelle cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 3064539
nr_throttled 0
throttled_usec 0
```

```bash
docker compose exec calculateur cat /sys/fs/cgroup/cpu.stat
```

```text
usage_usec 821586
nr_throttled 31
throttled_usec 2311270
```

Le calculateur a un `nr_throttled` élevé et a obtenu bien moins de temps (`usage_usec`) : c'est lui le goulot.

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-journaux
```

La stack et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : relier les traces, protéger les journaux et poser les quotas.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge compose-correlation-et-saturation
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run compose-correlation-et-saturation
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check compose-correlation-et-saturation
```
