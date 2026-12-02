#!/bin/sh
cr=$(printf '\r')
while read -r ligne && [ "$ligne" != "$cr" ] && [ -n "$ligne" ]; do :; done
printf 'HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\n'
cat /app/stock/valeur.txt
