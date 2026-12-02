# Faire tester une stack Compose par un job de CI

La leçon construit un script de CI qui décide du résultat par son code de
retour. Il refuse un arbre de travail modifié, attend la santé du service avant
les tests et nettoie ses conteneurs en succès comme en échec. Ce cours pratique
ces gestes un par un, sur une petite stack Compose : vous verrez ce qui casse
quand l'un d'eux manque, puis vous l'ajouterez.

Vous travaillez dans `~/essai-ci`, sur un dépôt `meteo` avec un service
`capteur` et un test `verif`, et des projets Compose `essai-ci*`. Le challenge
porte sur une autre stack, un autre dépôt et d'autres noms : vous le ferez
seul, à la fin.

Page associée : [Automatiser le build, les tests et la publication d'une image](https://www.stephane-robert.info/docs/conteneurisation/cicd-images/).

## 🔧 Avant de commencer

Lancez le lab :

```bash
dsoxlab run ci-tester-une-stack-compose
```

Vous êtes maintenant connecté à `docker.lab`, une Debian 13 où Docker et Compose
tournent. Créez le dépôt d'essai et rangez l'image de base dans une variable.
**Gardez le même terminal jusqu'au nettoyage** : la variable n'existe que dans
lui.

```bash
mkdir -p ~/essai-ci/meteo/capteur ~/essai-ci/meteo/tests && cd ~/essai-ci/meteo
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
```

Écrivez la stack. Le service `capteur` sert le contenu de
`capteur/temperature.txt`, mais il attend cinq secondes avant d'écouter, comme
un service qui charge ses données. Le service `verif`, du profil `tests`,
compare la réponse à `tests/attendu.txt`. `${COURT:?}` oblige à fournir le tag
de l'image.

```bash
cat > Dockerfile <<EOF
FROM $ALPINE
WORKDIR /app
COPY . /app
USER 10001
EOF
printf '.git\n.dockerignore\njob.sh\ncompose.yaml\nDockerfile\n' > .dockerignore
cat > compose.yaml <<'EOF'
services:
  capteur:
    build:
      context: .
    image: essai-meteo:${COURT:?}
    command: ["sh", "-c", "sleep 5; exec nc -lk -p 8080 -e sh /app/capteur/repondre.sh"]
    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/"]
      interval: 2s
      timeout: 2s
      retries: 10
  verif:
    image: essai-meteo:${COURT:?}
    profiles: ["tests"]
    command: ["sh", "/app/tests/verifier.sh"]
EOF
cat > capteur/repondre.sh <<'EOF'
#!/bin/sh
cr=$(printf '\r')
while read -r ligne && [ "$ligne" != "$cr" ] && [ -n "$ligne" ]; do :; done
printf 'HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\n'
cat /app/capteur/temperature.txt
EOF
cat > tests/verifier.sh <<'EOF'
#!/bin/sh
set -eu
observe=$(wget -q -O - http://capteur:8080/)
attendu=$(cat /app/tests/attendu.txt)
echo "observe : $observe"
echo "attendu : $attendu"
[ "$observe" = "$attendu" ]
EOF
echo 21C > capteur/temperature.txt; echo 21C > tests/attendu.txt
git init -q -b main . && git config user.name essai && git config user.email essai@lab.invalid
git add . && git commit -q -m "stack meteo" && git log --oneline
```

```text
À RELEVER
```

À RELEVER : date du relevé, version de Docker Engine et de Compose.

## 🏷️ Exercice 1 : une variable obligatoire arrête Compose

Sans `COURT`, Compose refuse de lire le fichier. Avec elle, il nomme l'image
d'après le commit :

```bash
docker compose config --images
COURT=$(git rev-parse --short=12 HEAD) docker compose config --images
```

```text
À RELEVER
```

Le premier appel échoue avec `required variable COURT is missing a value`. Un
job qui oublierait d'exporter le tag s'arrête donc tout de suite, au lieu de
construire une image sans nom de commit.

## ⏱️ Exercice 2 : tester avant la santé du service

Construisez l'image, démarrez la stack avec `up --detach`, puis lancez le test
aussitôt :

```bash
export COURT=$(git rev-parse --short=12 HEAD)
docker compose -p essai-ci build --quiet
docker compose -p essai-ci up --detach
docker compose -p essai-ci run --rm --no-deps verif; echo "CODE=$?"
docker compose -p essai-ci ps --format '{{.Service}} {{.Status}}'
```

```text
À RELEVER
```

`up --detach` rend la main dès que le conteneur est lancé. Le test part pendant
les cinq secondes où `capteur` n'écoute pas encore : la connexion est refusée,
et le test échoue alors que le service n'a rien de faux. `ps` montre le
conteneur `(health: starting)`. Retirez la stack, puis recommencez avec
`up --wait`, qui attend que la sonde de santé passe au vert :

```bash
docker compose -p essai-ci down --volumes
docker compose -p essai-ci up --wait --detach
docker compose -p essai-ci run --rm --no-deps verif; echo "CODE=$?"
docker compose -p essai-ci down --volumes
```

```text
À RELEVER
```

Cette fois le test observe `21C` et rend `0`. `--no-deps` évite de redémarrer
les services dont `verif` dépendrait : `capteur` tourne déjà.

## 🧹 Exercice 3 : un job qui échoue doit nettoyer quand même

Écrivez un premier job. `set -euo pipefail` arrête le script à la première
commande qui échoue, et le code de cette commande devient celui du script.
Faites ensuite échouer le test en commitant une valeur attendue différente :

```bash
cat > job.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
COURT=$(git rev-parse --short=12 HEAD)
export COURT
docker compose -p essai-ci build --quiet
docker compose -p essai-ci up --wait --detach
docker compose -p essai-ci run --rm --no-deps verif
docker compose -p essai-ci down --volumes
EOF
chmod +x job.sh
echo 25C > tests/attendu.txt && git add . && git commit -qm "attendu 25C"
./job.sh; echo "CODE=$?"
docker ps -a --filter label=com.docker.compose.project=essai-ci --format '{{.Names}} {{.Status}}'
```

```text
À RELEVER
```

Le job rend `1`, le code du test, et c'est juste. Mais le script s'est arrêté
avant sa dernière ligne : le conteneur `capteur` tourne encore. Sur un
exécuteur de CI partagé, ces restes s'accumulent à chaque échec. Retirez-les,
puis remplacez la dernière ligne par un `trap`, posé avant le build :
la commande qu'il porte s'exécute à chaque sortie du script, quelle qu'en soit
la raison.

```bash
docker compose -p essai-ci down --volumes
cat > job.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
COURT=$(git rev-parse --short=12 HEAD)
export COURT
trap 'docker compose -p essai-ci down --volumes --remove-orphans' EXIT
docker compose -p essai-ci build --quiet
docker compose -p essai-ci up --wait --detach
docker compose -p essai-ci run --rm --no-deps verif
EOF
git add job.sh && git commit -qm "job avec trap"
./job.sh; echo "CODE=$?"
docker ps -a --filter label=com.docker.compose.project=essai-ci --format '{{.Names}} {{.Status}}'
```

```text
À RELEVER
```

Le code reste `1`, et la dernière commande ne liste plus rien : le `trap` a
retiré le projet après l'échec.

## 🚫 Exercice 4 : refuser un arbre de travail modifié

Une image construite depuis des fichiers non commités porte un tag de commit
qui ne décrit pas son contenu. `git status --porcelain` n'affiche rien si et
seulement si l'arbre est propre : le job s'en sert pour refuser de partir.
Remettez d'abord la valeur attendue à `21C`.

```bash
echo 21C > tests/attendu.txt
cat > job.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -n "$(git status --porcelain)" ]; then
  echo "job.sh : arbre modifie, commitez ou annulez" >&2
  git status --short >&2
  exit 2
fi
COURT=$(git rev-parse --short=12 HEAD)
export COURT
trap 'docker compose -p essai-ci down --volumes --remove-orphans' EXIT
docker compose -p essai-ci build --quiet
docker compose -p essai-ci up --wait --detach
docker compose -p essai-ci run --rm --no-deps verif
EOF
git add . && git commit -qm "refus d'un arbre modifie, attendu 21C"
echo 30C > capteur/temperature.txt
./job.sh; echo "CODE=$?"
git checkout -- capteur/temperature.txt
./job.sh > /dev/null 2>&1; echo "CODE=$?"
```

```text
À RELEVER
```

Avec la modification, le job s'arrête avec le code `2` et nomme le fichier,
avant tout build. Une fois la modification annulée, il repasse à `0`.

## 👥 Exercice 5 : deux jobs en même temps

Lancez deux clones du dépôt en même temps : chacun appelle `job.sh`, avec le
même nom de projet `essai-ci`.

```bash
cd ~/essai-ci
git clone -q meteo job-a && git clone -q meteo job-b
(cd job-a && ./job.sh > ../a.log 2>&1; echo "job-a CODE=$?") &
(cd job-b && ./job.sh > ../b.log 2>&1; echo "job-b CODE=$?") &
wait
```

```text
À RELEVER
```

Les deux jobs partagent le même projet Compose : l'un démarre ou retire les
conteneurs de l'autre, et au moins un des deux échoue. Donnez à chaque
exécution son propre projet, nommé d'après le commit et le numéro de
processus `$$`, puis rejouez :

```bash
cat > meteo/job.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -n "$(git status --porcelain)" ]; then
  echo "job.sh : arbre modifie, commitez ou annulez" >&2
  git status --short >&2
  exit 2
fi
COURT=$(git rev-parse --short=12 HEAD)
export COURT
projet="essai-ci-${COURT}-$$"
trap 'docker compose -p "$projet" down --volumes --remove-orphans' EXIT
docker compose -p "$projet" build --quiet
docker compose -p "$projet" up --wait --detach
docker compose -p "$projet" run --rm --no-deps verif
EOF
git -C meteo commit -qam "un projet par execution"
git -C job-a pull -q && git -C job-b pull -q
(cd job-a && ./job.sh > ../a.log 2>&1; echo "job-a CODE=$?") &
(cd job-b && ./job.sh > ../b.log 2>&1; echo "job-b CODE=$?") &
wait
docker ps -a --format '{{.Names}}' | grep -c essai-ci
```

```text
À RELEVER
```

Les deux jobs rendent `0`, et aucun conteneur `essai-ci` ne reste. `$$` n'est
unique que sur une même machine : sur un exécuteur partagé, la leçon conseille
l'identifiant du job de la CI.

## 🧹 Nettoyage

Retirez les images construites par leur nom, puis les fichiers un par un :
`rmdir` refuse un répertoire qui n'est pas vide, ce qui vous prévient si un
fichier a échappé au nettoyage. Seuls les répertoires `.git` se retirent
d'un bloc, avec `rm -rf` : Git y protège ses objets en écriture.

```bash
cd ~/essai-ci
docker image ls essai-meteo --format '{{.Repository}}:{{.Tag}}' | xargs -r docker image rm
rm -f a.log b.log
for d in meteo job-a job-b; do
  rm -rf "$d/.git"
  rm -f "$d/Dockerfile" "$d/.dockerignore" "$d/compose.yaml" "$d/job.sh"
  rm -f "$d/capteur/repondre.sh" "$d/capteur/temperature.txt" "$d/tests/verifier.sh" "$d/tests/attendu.txt"
  rmdir "$d/capteur" "$d/tests" "$d"
done
cd ~ && rmdir ~/essai-ci
docker image ls essai-meteo --format '{{.Repository}}:{{.Tag}}' | wc -l
```

```text
À RELEVER
```

Revenez sur votre poste, puis contrôlez que le lab est revenu à son état de
départ :

```bash
exit
dsoxlab check
```

Le score vaut 0 : vous n'avez pas encore touché au challenge.

## 🎯 Le challenge

Lisez l'énoncé dans [challenge/README.fr.md](challenge/README.fr.md), puis
faites-le seul, sans revenir aux commandes de ce cours.
