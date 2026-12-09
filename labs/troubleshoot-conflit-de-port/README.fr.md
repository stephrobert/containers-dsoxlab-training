# Un port déjà pris

Deux conteneurs ne peuvent pas publier le même port. Le responsable n'est pas toujours un conteneur.

Page associée : [Publier un port Docker sans exposer tout l'hôte](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/).

## 🔧 Avant de commencer

```bash
dsoxlab run troubleshoot-conflit-de-port
```

Le lab prépare des conteneurs et occupe les ports 18200 et 18201. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 💢 1. Provoquer le conflit

```bash
docker run -d --name essai-premier -p 8401:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker run -d --name essai-second -p 8401:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
fb571e8df39f...
20e3efe1c541...
docker: Error response from daemon: failed to set up container networking: driver failed programming external connectivity on endpoint essai-second (5623f5a4a108...): Bind for 0.0.0.0:8401 failed: port is already allocated

Run 'docker run --help' for more information
```

`port is already allocated` : Docker a déjà donné ce port à un conteneur.

## 👻 2. Le conteneur refusé existe quand même

```bash
docker ps -a --filter name=essai-
```

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED                  STATUS                  PORTS                                     NAMES
20e3efe1c541   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Created                                                           essai-second
fb571e8df39f   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Up Less than a second   0.0.0.0:8401->80/tcp, [::]:8401->80/tcp   essai-premier
```

`essai-second` est à l'état `Created`. Il occupe son nom.

```bash
docker run -d --name essai-second -p 8402:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-second" is already in use by container "20e3efe1c541...". You have to remove (or rename) that container to be able to reuse that name.

Run 'docker run --help' for more information
```

Relancer avec le même nom donne une autre erreur : supprimez d'abord.

## 🕵️ 3. Trouver le conteneur qui tient le port

```bash
docker rm essai-second
docker ps --filter publish=8401
```

```text
essai-second
CONTAINER ID   IMAGE          COMMAND                  CREATED                  STATUS                  PORTS                                     NAMES
fb571e8df39f   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Up Less than a second   0.0.0.0:8401->80/tcp, [::]:8401->80/tcp   essai-premier
```

`--filter publish=` répond directement.

## 🖥️ 4. Quand ce n'est pas un conteneur

```bash
python3 -m http.server 8403 > /dev/null 2>&1 &
sleep 1
docker run -d --name essai-second -p 8403:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
a7647905376a...
docker: Error response from daemon: failed to set up container networking: driver failed programming external connectivity on endpoint essai-second (dbebecef9aaa...): failed to bind host port 0.0.0.0:8403/tcp: address already in use

Run 'docker run --help' for more information
```

Un programme de la machine écoute déjà sur 8403. Le message change : `address already in use`.

```bash
docker ps --filter publish=8403
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

La liste est vide : aucun conteneur n'est en cause.

```bash
sudo ss -ltnp 'sport = :8403'
```

```text
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      5            0.0.0.0:8403      0.0.0.0:*    users:(("python3",pid=12336,fd=3))
```

`ss` liste les ports en écoute. La dernière colonne nomme le programme et son PID.

## ✅ 5. Libérer ou choisir un autre port

```bash
kill %1
docker rm essai-second
docker run -d --name essai-second -p 8403:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-second
```

```text
essai-second
56ea80bdadec...
80/tcp -> 0.0.0.0:8403
80/tcp -> [::]:8403
```

On arrête le programme, ou on publie ailleurs.

## 🧹 Nettoyage

```bash
docker rm -f essai-premier essai-second
```

Les conteneurs d'essai ont disparu.

## 🎯 Le challenge

À vous : deux ports sont pris, par deux responsables différents.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge troubleshoot-conflit-de-port
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run troubleshoot-conflit-de-port
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check troubleshoot-conflit-de-port
```
