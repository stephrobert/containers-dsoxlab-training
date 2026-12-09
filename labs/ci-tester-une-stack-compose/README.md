# Have a CI script test a Compose stack

A CI job boils down to a script. Its **exit code** says whether all is well: `0` for yes, anything else for no. This course builds that script step by step.

Related page: [Automate the build, tests and publication of an image](https://www.stephane-robert.info/en/docs/docker/automate-build-tests-and-publication-of-an-image/).

## 🔧 Before you start

```bash
dsoxlab run ci-tester-une-stack-compose
```

The lab prepares a service in `/opt/lab-ci-relais`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. A small stack with a test

```bash
mkdir essai-ci
cd essai-ci
```

Everything happens in a practice folder.

`verif` is a test: it passes only if `VALUE` is `21`. Without `VALEUR` it is `20`: the test fails. `$$` writes a single `$` for Compose.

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

## 🔢 2. The exit code decides

```bash
docker compose -p essai-ci run --rm verif
echo "code : $?"
```

```text
valeur=20

code : 1
```

`-p essai-ci` names the project. `$?` is the last command's code: `1`, the test failed.

```bash
VALEUR=21 docker compose -p essai-ci run --rm verif
echo "code : $?"
```

```text
valeur=21
code : 0
```

With the right value the code is `0`.

## 🧹 3. The script that leaves leftovers

`set -e` stops the script at the first failing command. But then the last line, the cleanup, never runs.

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

The test fails and the script returns `1`, as wanted.

```bash
docker ps --quiet --filter name=essai-ci
```

```text
4a7f97472769
```

An identifier shows up: the `capteur` container still runs. On a CI server such leftovers pile up.

```bash
docker compose -p essai-ci down --volumes
```

## 🪤 4. Clean up in every case with trap

`trap '…' EXIT` registers a command run when the script exits, whether it succeeds or fails.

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

The code stays `1`: the cleanup does not hide the failure.

```bash
docker ps --quiet --filter name=essai-ci
```

Nothing shows up: no leftovers any more.

## 🌿 5. Refuse a modified tree

```bash
git init -q
git config user.name essai
git config user.email essai@example.org
git add .
git commit -q -m depart
git status --porcelain
```

The repository is created and everything is saved (*commit*). `git status --porcelain` shows nothing: the tree is clean.

```bash
echo deux > note.txt
git status --porcelain
git restore note.txt
```

```text
 M note.txt
```

`M` before the name: file modified and not saved. A test run there says nothing about the commit. `git restore` undoes the change.

## 🔀 6. Two jobs at once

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

Two project names, two stacks side by side. With the same name, the second job would touch the first one's containers.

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

`$$` is the number of the running process. Two jobs in parallel have two different numbers: a good suffix for a unique project name.

## 🏁 7. Put it all together

The script checks the tree (code `2` before anything starts), takes a unique project name and always cleans up.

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

Clean tree, right value: `0`.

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

Modified tree: the script stops with `2`, names the file and started nothing.

```bash
docker ps --quiet --filter name=essai-ci
```

No leftovers.

## 🧹 Clean up

```bash
cd
rm -r essai-ci
```

The practice folder is gone, and no `essai-ci` container remains.

## 🎯 The challenge

Your turn: fix the CI script of another stack, with its four cases (success, failure, modified tree, two jobs).

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge ci-tester-une-stack-compose
```

Connect again to work:

```bash
dsoxlab run ci-tester-une-stack-compose
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check ci-tester-une-stack-compose
```
