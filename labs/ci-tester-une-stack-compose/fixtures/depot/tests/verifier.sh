#!/bin/sh
set -eu
observe=$(wget -q -O - http://front:8080/)
attendu="relais:$(cat /app/tests/attendu.txt)"
echo "valeur observee : $observe"
echo "valeur attendue : $attendu"
[ "$observe" = "$attendu" ]
