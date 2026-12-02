#!/usr/bin/env bash
# Job de CI de la stack relais : construire, tester, nettoyer.
set -euo pipefail
cd "$(dirname "$0")"

COURT=$(git rev-parse --short=12 HEAD)
export COURT

docker compose -p relais-ci build --quiet
docker compose -p relais-ci up --detach
docker compose -p relais-ci run --rm --no-deps verif
docker compose -p relais-ci down --volumes
