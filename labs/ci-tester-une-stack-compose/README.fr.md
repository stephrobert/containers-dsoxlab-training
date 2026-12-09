# Faire tester une stack Compose par un script de CI

Un job de CI se résume à un script. Son **code de sortie** dit si tout va bien : `0` pour oui, autre chose pour non. Ce cours construit ce script pas à pas.

Page associée : [Automatiser le build, les tests et la publication d'une image](https://www.stephane-robert.info/docs/conteneurisation/cicd-images/).

## 🔧 Avant de commencer

```bash
dsoxlab run ci-tester-une-stack-compose
```

Le lab prépare un service dans `/opt/lab-ci-relais`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Une petite stack avec un test

```bash
mkdir essai-ci
cd essai-ci
```

Tout se passe dans un dossier d'essai.

`verif` est un test : il réussit seulement si `VALEUR` vaut `21`. Sans `VALEUR`, elle vaut `20` : le test échoue. `$$` écrit un seul `$` pour Compose.

```bash
nano compose.yaml
```

```yaml
services:
  capteur:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    command: sleep 600
  verif:
    image: alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
    profiles: ["tests"]
    command: sh -c 'echo valeur=$$VALEUR; test "$$VALEUR" = 21'
    environment:
      VALEUR: ${VALEUR:-20}
```

```bash
echo un > note.txt
```

## 🔢 2. Le code de sortie décide

```bash
docker compose -p essai-ci run --rm verif
echo "code : $?"
```

```text
valeur=20

code : 1
```

`-p essai-ci` donne un nom au projet. `$?` est le code de la dernière commande : `1`, le test a échoué.

```bash
VALEUR=21 docker compose -p essai-ci run --rm verif
echo "code : $?"
```

```text
valeur=21
code : 0
```

Avec la bonne valeur, le code est `0`.

## 🧹 3. Le script qui laisse des restes

`set -e` arrête le script à la première commande en échec. Mais alors la dernière ligne, le nettoyage, ne s'exécute jamais.

```bash
nano essai.sh
```

```bash
#!/usr/bin/env bash
set -e
docker compose -p essai-ci up -d
docker compose -p essai-ci run --rm verif
docker compose -p essai-ci down --volumes
```

```bash
bash essai.sh
echo "code : $?"
```

```text
valeur=20

code : 1
```

Le test échoue, le script rend `1`, comme voulu.

```bash
docker ps --quiet --filter name=essai-ci
```

```text
4a7f97472769
```

Un identifiant s'affiche : le conteneur `capteur` tourne encore. Sur un serveur de CI, ces restes s'accumulent.

```bash
docker compose -p essai-ci down --volumes
```

## 🪤 4. Nettoyer dans tous les cas avec trap

`trap '…' EXIT` enregistre une commande jouée à la sortie du script, qu'il réussisse ou échoue.

```bash
nano essai.sh
```

```bash
#!/usr/bin/env bash
set -e
trap 'docker compose -p essai-ci down --volumes' EXIT
docker compose -p essai-ci up -d
docker compose -p essai-ci run --rm verif
```

```bash
bash essai.sh
echo "code : $?"
```

```text
valeur=20

code : 1
```

Le code reste `1` : le nettoyage ne masque pas l'échec.

```bash
docker ps --quiet --filter name=essai-ci
```

Rien ne s'affiche : plus aucun reste.

## 🌿 5. Refuser un arbre modifié

```bash
git init -q
git config user.name essai
git config user.email essai@example.org
git add .
git commit -q -m depart
git status --porcelain
```

Le dépôt est créé, tout est enregistré (*commit*). `git status --porcelain` ne montre rien : l'arbre est propre.

```bash
echo deux > note.txt
git status --porcelain
git restore note.txt
```

```text
 M note.txt
```

`M` devant le nom : fichier modifié, pas enregistré. Un test joué là ne dit rien sur le commit. `git restore` annule la modification.

## 🔀 6. Deux jobs en même temps

```bash
docker compose -p essai-ci-a up -d capteur
docker compose -p essai-ci-b up -d capteur
docker compose ls
```

```text
NAME                STATUS              CONFIG FILES
essai-ci-a          running(1)          /home/ansible/essai-ci/compose.yaml
essai-ci-b          running(1)          /home/ansible/essai-ci/compose.yaml
```

Deux noms de projet, deux stacks côte à côte. Avec le même nom, le second job toucherait aux conteneurs du premier.

```bash
docker compose -p essai-ci-a down --volumes
docker compose -p essai-ci-b down --volumes
```

```bash
echo "ce shell : $$"
bash -c 'echo "un autre : $$"'
```

```text
ce shell : 41783
un autre : 43013
```

`$$` est le numéro du processus en cours. Deux jobs en parallèle ont deux numéros différents : c'est un bon suffixe pour un nom de projet unique.

## 🏁 7. Assembler le tout

Le script vérifie l'arbre (code `2` avant tout démarrage), prend un nom de projet unique, et nettoie toujours.

```bash
nano essai.sh
```

```bash
#!/usr/bin/env bash
set -e
if [ -n "$(git status --porcelain)" ]; then
  echo "arbre modifié :"
  git status --porcelain
  exit 2
fi
PROJET=essai-ci-$$
trap 'docker compose -p $PROJET down --volumes' EXIT
docker compose -p $PROJET up -d
docker compose -p $PROJET run --rm verif
```

```bash
git commit -q -am v3
VALEUR=21 bash essai.sh
echo "code : $?"
```

```text
valeur=21
code : 0
```

Arbre propre, bonne valeur : `0`.

```bash
echo trois > note.txt
VALEUR=21 bash essai.sh
echo "code : $?"
```

```text
arbre modifié :
 M note.txt
code : 2
```

Arbre modifié : le script s'arrête en `2`, nomme le fichier, et n'a rien démarré.

```bash
docker ps --quiet --filter name=essai-ci
```

Aucun reste.

## 🧹 Nettoyage

```bash
cd
rm -r essai-ci
```

Le dossier d'essai a disparu, et aucun conteneur `essai-ci` ne reste.

## 🎯 Le challenge

À vous : corriger le script de CI d'une autre stack, avec ses quatre cas (succès, échec, arbre modifié, deux jobs).

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge ci-tester-une-stack-compose
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run ci-tester-une-stack-compose
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check ci-tester-une-stack-compose
```
