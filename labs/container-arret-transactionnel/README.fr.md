# Arrêter un service sans perdre son travail

`docker stop` prévient d'abord, puis force. Vous allez voir les deux, et ce qu'un programme doit faire pour finir son travail.

Page associée : [Racine en lecture seule, et arrêt sans perte](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/racine-en-lecture-seule/).

## 🔧 Avant de commencer

```bash
dsoxlab run container-arret-transactionnel
```

Le lab prépare un service dans `/opt/dsoxlab-container-arret-transactionnel`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📄 1. Un petit service qui sait s'arrêter

Créez ce fichier. `trap fin TERM` dit : quand le signal `TERM` arrive, exécute `fin`. Un signal est un message envoyé à un programme.

```bash
nano essai-service.sh
```

```sh
fin() {
  echo "demande d'arrêt reçue"
  sleep 2
  echo "travail terminé"
  exit 0
}
trap fin TERM
echo "prêt"
while true; do sleep 1; done
```

## ✅ 2. L'arrêt propre

```bash
docker run -d --name essai-propre -v "$PWD/essai-service.sh:/service.sh:ro" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh /service.sh
time docker stop essai-propre
```

```text
f0630d11122a...
essai-propre

real	0m3.158s
user	0m0.013s
sys	0m0.000s
```

```bash
docker logs essai-propre
docker ps -a --filter name=essai-propre
```

```text
prêt
demande d'arrêt reçue
travail terminé
CONTAINER ID   IMAGE           COMMAND            CREATED         STATUS                              PORTS     NAMES
f0630d11122a   alpine:3.24.3   "sh /service.sh"   3 seconds ago   Exited (0) Less than a second ago             essai-propre
```

`docker stop` envoie `TERM`. Le service termine, et sort avec le code `0`, lu dans `Exited (0)`.

## ⏱️ 3. Pas assez de temps

```bash
docker start essai-propre
sleep 2
docker stop -t 1 essai-propre
docker logs --tail 2 essai-propre
docker ps -a --filter name=essai-propre
```

```text
essai-propre
essai-propre
prêt
demande d'arrêt reçue
CONTAINER ID   IMAGE           COMMAND            CREATED         STATUS                                PORTS     NAMES
f0630d11122a   alpine:3.24.3   "sh /service.sh"   7 seconds ago   Exited (137) Less than a second ago             essai-propre
```

`-t 1` ne laisse qu'une seconde. Docker force ensuite avec `KILL` : « travail terminé » manque et le code est `137`.

## 🙉 4. Un programme qui n'écoute pas

```bash
docker run -d --name essai-sourd alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
time docker stop essai-sourd
docker ps -a --filter name=essai-sourd
```

```text
adf81bcabb9f...
essai-sourd

real	0m10.210s
user	0m0.009s
sys	0m0.009s
CONTAINER ID   IMAGE           COMMAND       CREATED          STATUS                                PORTS     NAMES
adf81bcabb9f   alpine:3.24.3   "sleep 600"   10 seconds ago   Exited (137) Less than a second ago             essai-sourd
```

`sleep`, premier processus du conteneur, ignore `TERM`. Docker attend dix secondes puis force.

## 🧊 5. Un conteneur en lecture seule

```bash
docker run --rm --read-only alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /essai
```

```text
touch: /essai: Read-only file system
```

`--read-only` interdit d'écrire dans le conteneur.

```bash
docker run --rm --read-only -v essai-etat:/data alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo garde > /data/fichier'
docker run --rm -v essai-etat:/data alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /data/fichier
```

```text
garde
```

Seuls les volumes restent inscriptibles : c'est là que vont les données.

## 🎛️ 6. Régler sans reconstruire

```bash
docker run --rm -e MODE=essai alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a printenv MODE
```

```text
essai
```

`-e` passe une variable. La même image sert avec des réglages différents.

## 🧹 Nettoyage

```bash
docker rm -f essai-propre essai-sourd
docker volume rm essai-etat
rm essai-service.sh
```

Les conteneurs, le volume et le fichier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service perd une écriture à chaque arrêt.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge container-arret-transactionnel
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run container-arret-transactionnel
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check container-arret-transactionnel
```
