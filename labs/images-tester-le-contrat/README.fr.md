# Écrire un test qui refuse une image cassée

Un test utile répond par son **code de sortie** : `0` pour accepter, autre chose pour refuser. Un test qui accepte tout ne sert à rien.

Page associée : [Tester le contrat d'une image](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/tester-une-image/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-tester-le-contrat
```

Le lab prépare le dossier `/opt/dsoxlab-images-tester-le-contrat`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🙈 1. Un test qui accepte tout

```bash
mkdir essai-tests
cd essai-tests
```

Tout se passe dans un dossier d'essai.

La commande `false` échoue toujours.

```bash
nano test.sh
```

```bash
#!/bin/bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a false
echo "image acceptee"
```

```bash
bash test.sh
echo $?
```

```text
image acceptee
0
```

`$?` est le code de la dernière commande. Le script a continué après l'échec et rend `0`.

## 🚫 2. Refuser vraiment

`||` exécute la suite seulement si la commande échoue.

```bash
nano test.sh
```

```bash
#!/bin/bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a false || { echo "REFUSE"; exit 1; }
echo "image acceptee"
```

```bash
bash test.sh
echo $?
```

```text
REFUSE
1
```

## 🌐 3. Une erreur 500 prise pour un succès

```bash
docker run -d --init --name essai-web -p 127.0.0.1:8099:8080 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a \
  nc -lk -p 8080 -e printf 'HTTP/1.1 500 Panne\r\nContent-Length: 3\r\n\r\nko\n'
```

Ce petit serveur répond toujours « erreur 500 ».

```bash
sleep 1
curl -s http://127.0.0.1:8099
echo $?
```

```text
ko
0
```

```bash
curl -fsS http://127.0.0.1:8099
echo $?
```

```text
curl: (22) The requested URL returned error: 500
22
```

Sans `-f`, `curl` rend `0` dès qu'il reçoit une réponse. Avec `-f`, une erreur du serveur fait échouer la commande.

## 📣 4. Lire le message d'une image qui refuse de démarrer

```bash
docker run --name essai-dit alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo VARIABLE manquante >&2; exit 1'
echo $?
```

```text
VARIABLE manquante
1
```

```bash
docker logs essai-dit 2>&1 | grep -c manquante
```

```text
1
```

Le message est sorti sur le canal des erreurs. `2>&1` le renvoie avec la sortie normale pour que `grep` le lise. `-c` compte les lignes trouvées.

## ⏳ 5. Ne jamais attendre sans fin

```bash
timeout 3 docker run --rm --init --name essai-long alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
echo $?
```

```text
124
```

`timeout 3` coupe la commande après trois secondes et rend `124`. `--init` est nécessaire : sans lui, `sleep` ignore la demande d’arrêt et l’attente continue.

## 🧹 6. Nettoyer même quand le test échoue

`trap ... EXIT` exécute la commande quand le script se termine, quelle qu'en soit la raison.

```bash
nano trap.sh
```

```bash
#!/bin/bash
trap 'docker rm -f essai-temoin > /dev/null' EXIT
docker run -d --name essai-temoin alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600 > /dev/null
echo "test en cours"
exit 1
```

```bash
bash trap.sh
docker ps -a --filter name=essai-temoin
```

```text
test en cours
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

Aucun conteneur ne reste.

## 🧹 Nettoyage

```bash
docker rm -f essai-web essai-dit essai-long
cd
rm -r essai-tests
```

Les conteneurs et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : écrire le script qui accepte la bonne image et refuse les autres.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-tester-le-contrat
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-tester-le-contrat
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-tester-le-contrat
```
