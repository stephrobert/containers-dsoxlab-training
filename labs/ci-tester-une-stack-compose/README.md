# Make a CI job test a Compose stack

The lesson builds a CI script whose return code decides the result. It refuses
a modified working tree, waits for the service to be healthy before the tests,
and cleans up its containers on success as on failure. This course practises
these gestures one by one, on a small Compose stack: you will see what breaks
when one of them is missing, then add it.

You work in `~/essai-ci`, on a `meteo` repository with a `capteur` service and
a `verif` test, and `essai-ci*` Compose projects. The challenge uses another
stack, another repository and other names: you will do it on your own, at the
end.

Related page: [Automate the build, tests and publication of an image](https://www.stephane-robert.info/en/docs/docker/automate-build-tests-and-publication-of-an-image/).

## 🔧 Before you start

Start the lab:

```bash
dsoxlab run ci-tester-une-stack-compose
```

You are now connected to `docker.lab`, a Debian 13 machine where Docker and
Compose run. Create the trial repository and store the base image in a
variable. **Keep the same terminal until the cleanup**: the variable only
exists in it.

```bash
mkdir -p ~/essai-ci/meteo/capteur ~/essai-ci/meteo/tests && cd ~/essai-ci/meteo
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
```

Write the stack. The `capteur` service serves the content of
`capteur/temperature.txt`, but it waits five seconds before listening, like a
service that loads its data. The `verif` service, in the `tests` profile,
compares the answer with `tests/attendu.txt`. `${COURT:?}` makes the image tag
mandatory.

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
37d31be stack meteo
```

The outputs of this course were recorded on this machine on 2 December
2026, with Docker Engine 29.9.2 and Compose 5.6.1. The commits, the
generated container names and the image IDs change from one run to the
next.

## 🏷️ Exercise 1: a mandatory variable stops Compose

Without `COURT`, Compose refuses to read the file. With it, it names the image
after the commit:

```bash
docker compose config --images
COURT=$(git rev-parse --short=12 HEAD) docker compose config --images
```

```text
error while interpolating services.capteur.image: required variable COURT is missing a value
error while interpolating services.verif.image: required variable COURT is missing a value
essai-meteo:37d31be171a2
```

The first call fails with `required variable COURT is missing a value`. A job
that forgets to export the tag therefore stops at once, instead of building an
image with no commit name.

## ⏱️ Exercise 2: testing before the service is healthy

Build the image, start the stack with `up --detach`, then run the test right
away:

```bash
export COURT=$(git rev-parse --short=12 HEAD)
docker compose -p essai-ci build --quiet
docker compose -p essai-ci up --detach
docker compose -p essai-ci run --rm --no-deps verif; echo "CODE=$?"
docker compose -p essai-ci ps --format '{{.Service}} {{.Status}}'
```

```text
 Image essai-meteo:37d31be171a2 Building 
 Image essai-meteo:37d31be171a2 Built 
 Network essai-ci_default Creating 
 Network essai-ci_default Creating 
 Network essai-ci_default Created 
 Network essai-ci_default Created 
 Container essai-ci-capteur-1 Creating 
 Container essai-ci-capteur-1 Created 
 Container essai-ci-capteur-1 Starting 
 Container essai-ci-capteur-1 Started 
 Container essai-ci-verif-run-0ef37e363b2f Creating 
 Container essai-ci-verif-run-0ef37e363b2f Created 
wget: can't connect to remote host (172.18.0.2): Connection refused

CODE=1
capteur Up Less than a second (health: starting)
```

`up --detach` returns as soon as the container is started. The test runs
during the five seconds when `capteur` is not listening yet: the connection is
refused, and the test fails although nothing is wrong with the service. `ps`
shows the container `(health: starting)`. Remove the stack, then start again
with `up --wait`, which waits for the health check to turn green:

```bash
docker compose -p essai-ci down --volumes
docker compose -p essai-ci up --wait --detach
docker compose -p essai-ci run --rm --no-deps verif; echo "CODE=$?"
docker compose -p essai-ci down --volumes
```

```text
 Container essai-ci-capteur-1 Stopping 
 Container essai-ci-capteur-1 Stopped 
 Container essai-ci-capteur-1 Removing 
 Container essai-ci-capteur-1 Removed 
 Network essai-ci_default Removing 
 Network essai-ci_default Removed 
 Network essai-ci_default Creating 
 Network essai-ci_default Creating 
 Network essai-ci_default Created 
 Network essai-ci_default Created 
 Container essai-ci-capteur-1 Creating 
 Container essai-ci-capteur-1 Created 
 Container essai-ci-capteur-1 Starting 
 Container essai-ci-capteur-1 Started 
 Container essai-ci-capteur-1 Waiting 
 Container essai-ci-capteur-1 Healthy 
 Container essai-ci-verif-run-29c480fb9779 Creating 
 Container essai-ci-verif-run-29c480fb9779 Created 
observe : 21C
attendu : 21C
CODE=0
 Container essai-ci-capteur-1 Stopping 
 Container essai-ci-capteur-1 Stopped 
 Container essai-ci-capteur-1 Removing 
 Container essai-ci-capteur-1 Removed 
 Network essai-ci_default Removing 
 Network essai-ci_default Removed 
```

This time the test observes `21C` and returns `0`. `--no-deps` avoids
restarting the services `verif` would depend on: `capteur` already runs.

## 🧹 Exercise 3: a failing job must still clean up

Write a first job. `set -euo pipefail` stops the script at the first command
that fails, and that command's code becomes the script's code. Then make the
test fail by committing a different expected value:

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
 Image essai-meteo:60f81175e329 Building 
 Image essai-meteo:60f81175e329 Built 
 Network essai-ci_default Creating 
 Network essai-ci_default Creating 
 Network essai-ci_default Created 
 Network essai-ci_default Created 
 Container essai-ci-capteur-1 Creating 
 Container essai-ci-capteur-1 Created 
 Container essai-ci-capteur-1 Starting 
 Container essai-ci-capteur-1 Started 
 Container essai-ci-capteur-1 Waiting 
 Container essai-ci-capteur-1 Healthy 
 Container essai-ci-verif-run-3374d264cff1 Creating 
 Container essai-ci-verif-run-3374d264cff1 Created 
observe : 21C
attendu : 25C

CODE=1
essai-ci-capteur-1 Up 7 seconds (healthy)
```

The job returns `1`, the test's code, which is right. But the script stopped
before its last line: the `capteur` container still runs. On a shared CI
runner, these leftovers pile up on every failure. Remove them, then replace
the last line with a `trap`, set before the build: the command it holds runs
on every exit of the script, whatever the reason.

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
 Container essai-ci-capteur-1 Stopping 
 Container essai-ci-capteur-1 Stopped 
 Container essai-ci-capteur-1 Removing 
 Container essai-ci-capteur-1 Removed 
 Network essai-ci_default Removing 
 Network essai-ci_default Removed 
 Image essai-meteo:2f55e46785b0 Building 
 Image essai-meteo:2f55e46785b0 Built 
 Network essai-ci_default Creating 
 Network essai-ci_default Creating 
 Network essai-ci_default Created 
 Network essai-ci_default Created 
 Container essai-ci-capteur-1 Creating 
 Container essai-ci-capteur-1 Created 
 Container essai-ci-capteur-1 Starting 
 Container essai-ci-capteur-1 Started 
 Container essai-ci-capteur-1 Waiting 
 Container essai-ci-capteur-1 Healthy 
 Container essai-ci-verif-run-ae5f3e2dcecb Creating 
 Container essai-ci-verif-run-ae5f3e2dcecb Created 
observe : 21C
attendu : 25C

 Container essai-ci-capteur-1 Stopping 
 Container essai-ci-capteur-1 Stopped 
 Container essai-ci-capteur-1 Removing 
 Container essai-ci-capteur-1 Removed 
 Network essai-ci_default Removing 
 Network essai-ci_default Removed 
CODE=1
```

The code is still `1`, and the last command lists nothing: the `trap` removed
the project after the failure.

## 🚫 Exercise 4: refuse a modified working tree

An image built from uncommitted files carries a commit tag that does not
describe its content. `git status --porcelain` prints nothing if and only if
the tree is clean: the job uses it to refuse to start. First set the expected
value back to `21C`.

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
job.sh : arbre modifie, commitez ou annulez
 M capteur/temperature.txt
CODE=2
CODE=0
```

With the change, the job stops with code `2` and names the file, before any
build. Once the change is undone, it returns `0` again.

## 👥 Exercise 5: two jobs at the same time

Start two clones of the repository at the same time: each one calls `job.sh`,
with the same `essai-ci` project name.

```bash
cd ~/essai-ci
git clone -q meteo job-a && git clone -q meteo job-b
(cd job-a && ./job.sh > ../a.log 2>&1; echo "job-a CODE=$?") &
(cd job-b && ./job.sh > ../b.log 2>&1; echo "job-b CODE=$?") &
wait
```

```text
job-b CODE=0
job-a CODE=1
```

Both jobs share the same Compose project: one starts or removes the other's
containers, and at least one of them fails. Give each run its own project,
named after the commit and the process number `$$`, then run again:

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
job-a CODE=0
job-b CODE=0
0
```

Both jobs return `0`, and no `essai-ci` container is left. `$$` is only unique
on one machine: on a shared runner, the lesson recommends the CI job
identifier.

## 🧹 Cleanup

Remove the built images by name, then the files one by one: `rmdir` refuses a
directory that is not empty, which warns you if a file escaped the cleanup.
Only the `.git` directories are removed in one go, with `rm -rf`: Git
write-protects its objects there.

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
Untagged: essai-meteo:2f55e46785b0
Deleted: sha256:de2b8c6a21898d47de1ebdcca309db04b4f380b194f7c21727d862591ded6bd5
Untagged: essai-meteo:60f81175e329
Deleted: sha256:5d69a9a84edbd4a3844862a1b588da26cde0e73ed725a6b202d156bc5773deed
Untagged: essai-meteo:776a7258a062
Deleted: sha256:d0fca420aa3dba3b4b3cb7dcecf9c402fb8f9d5c42d404538624789cbbf22e14
Untagged: essai-meteo:37d31be171a2
Deleted: sha256:99acae300040f27df2bd61e184582e95b4ae16db89f32d105654da8b51dcd5ea
Untagged: essai-meteo:c9c36b3db6f8
Deleted: sha256:aa97fa5f8554a50cce15348f1df107d1f17e386971c01ebce1ea13ae404191a4
0
```

Go back to your workstation, then check that the lab is back to its starting
state:

```bash
exit
dsoxlab check
```

The score is 0: you have not touched the challenge yet.

## 🎯 The challenge

Read the brief in [challenge/README.md](challenge/README.md), then do it on
your own, without going back to the commands of this course.
