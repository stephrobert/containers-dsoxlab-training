#!/bin/sh
# Le front charge son cache avant d'écouter : il lui faut quelques secondes.
sleep 8
exec nc -lk -p 8080 -e sh /app/front/repondre.sh
