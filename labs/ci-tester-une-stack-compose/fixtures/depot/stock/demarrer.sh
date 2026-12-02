#!/bin/sh
exec nc -lk -p 8080 -e sh /app/stock/repondre.sh
