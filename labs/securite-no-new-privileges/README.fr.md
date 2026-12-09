# Interdire de gagner des droits

Certains programmes portent le droit **setuid** : ils s'exécutent avec les pouvoirs de leur propriétaire, souvent root. `no-new-privileges` coupe ce mécanisme dans le conteneur.

Page associée : [Durcir le runtime : capabilities et privilèges](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/securite/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-no-new-privileges
```

Le lab prépare un service dans `/opt/dsoxlab-securite-no-new-privileges`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧪 1. Fabriquer un programme setuid

```bash
mkdir essai-gain
cd essai-gain
```

Tout se passe dans un dossier d'essai.

On copie un petit programme et on lui donne le droit `4755` : le `4` est le bit setuid.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN cp /usr/bin/iconv /usr/local/bin/lit && chmod 4755 /usr/local/bin/lit
```

```bash
docker build -q -t essai-gain .
```

```text
sha256:43966080226bd9a2719b5261d655c95180963946d25a128584fb52dd4ade5fee
```

## 👤 2. Le lancer sans être root

```bash
docker run --rm --user 1000:1000 essai-gain cat /etc/shadow
docker run --rm --user 1000:1000 essai-gain lit /etc/shadow
```

```text
cat: can't open '/etc/shadow': Permission denied
root:*::0:::::
bin:!::0:::::
daemon:!::0:::::
lp:!::0:::::
sync:!::0:::::
shutdown:!::0:::::
halt:!::0:::::
mail:!::0:::::
news:!::0:::::
uucp:!::0:::::
cron:!::0:::::
ftp:!::0:::::
sshd:!::0:::::
games:!::0:::::
ntp:!::0:::::
guest:!::0:::::
nobody:!::0:::::
```

`cat` est refusé : l'utilisateur 1000 ne lit pas ce fichier. Mais `lit`, copie de `iconv` avec le bit setuid, le lit avec les droits de root.

## 🛑 3. Avec la barrière

```bash
docker run --rm --user 1000:1000 --security-opt no-new-privileges essai-gain lit /etc/shadow
```

```text
iconv: /etc/shadow: Permission denied
```

Refusé : le droit setuid n'a plus d'effet.

## 🔬 4. Le constater dans le processus

```bash
docker run --rm --security-opt no-new-privileges essai-gain grep NoNewPrivs /proc/1/status
```

```text
NoNewPrivs:	1
```

`1` : la barrière est active.

## 📝 5. Dans un fichier Compose

`security_opt` accepte `no-new-privileges:true`.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: essai-gain
    user: "1000:1000"
    command: sleep 600
    security_opt:
      - no-new-privileges:true
```

```bash
docker compose up -d
sleep 1
docker compose exec worker lit /etc/shadow
```

```text
iconv: /etc/shadow: Permission denied
```

## 🧹 Nettoyage

```bash
docker compose down
cd
rm -r essai-gain
docker rmi essai-gain
```

La stack, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un programme setuid donne root à un service qui n'en a pas besoin.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-no-new-privileges
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-no-new-privileges
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-no-new-privileges
```
