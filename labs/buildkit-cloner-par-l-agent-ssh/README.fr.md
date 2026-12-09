# Cloner un dépôt privé sans donner sa clé à l'image

Un **agent SSH** garde votre clé en mémoire et signe à votre place. Le build peut lui demander une signature sans jamais voir la clé.

Page associée : [BuildKit : secrets de build et accès privé](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/build/buildkit/).

## 🔧 Avant de commencer

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

Le lab prépare un serveur Git et une clé dans `/opt/lab-buildkit-agent`. Ils servent au challenge : **n'y touchez pas pendant le cours**. Le cours lance son propre serveur, sur le port `2297`.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔐 1. Une clé et un agent

```bash
mkdir essai-agent
cd essai-agent
```

Tout se passe dans un dossier d'essai.

```bash
ssh-keygen -t ed25519 -N '' -f cle-essai -q
eval "$(ssh-agent -s)"
ssh-add cle-essai
```

```text
Agent pid 7126
Identity added: cle-essai (ansible@docker.lab)
```

`-N ''` crée une clé sans mot de passe, pour l'exercice seulement. `eval` démarre l'agent et prépare le terminal à lui parler. `ssh-add` lui confie la clé. Gardez ce terminal jusqu'au bout.

## 🖥️ 2. Lancer un serveur Git d'essai

```bash
mkdir serveur contexte
cp cle-essai.pub serveur/autorisee.pub
```

```bash
HOTE=$(hostname -I | cut -d' ' -f1)
echo $HOTE
```

`HOTE` retient l'adresse de la machine.

```bash
docker run -d --name essai-git -p 2297:2297 \
  -e PORT=2297 -e DEPOT=bibliotheque -e FICHIER=version.txt -e CONTENU=bibliotheque-2.4 \
  -v ~/essai-agent/serveur:/hote:ro \
  -v /opt/lab-buildkit-agent/depot-git.sh:/depot-git.sh:ro \
  alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh /depot-git.sh
```

Le script `depot-git.sh`, fourni par le lab, crée un dépôt qui n'accepte que votre clé. `-e` donne ses réglages.

```bash
sleep 15
docker logs essai-git
```

```text
Server listening on 0.0.0.0 port 2297.
```

## 🧪 3. Le build doit connaître le serveur

`--mount=type=ssh` prête l'agent à ce seul `RUN`. `required=true` fait échouer le build si on oublie de le prêter.

```bash
nano contexte/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
ARG DEPOT_HOTE
RUN apk add --no-cache git openssh-client
COPY known_hosts /root/.ssh/known_hosts
RUN --mount=type=ssh,required=true \
    git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque
CMD cat /bibliotheque/version.txt
```

```bash
touch contexte/known_hosts
docker build --progress=plain --ssh default --build-arg DEPOT_HOTE=$HOTE -t essai-agent:1 contexte
```

```text
#8 0.201 Host key verification failed.
#8 0.201 fatal: Could not read from remote repository.
#8 ERROR: process "/bin/sh -c git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque" did not complete successfully: exit code: 128
0.201 Host key verification failed.
0.201 fatal: Could not read from remote repository.
ERROR: failed to build: failed to solve: process "/bin/sh -c git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque" did not complete successfully: exit code: 128
```

Échec : le fichier `known_hosts` est vide, le build refuse un serveur inconnu.

## 🪪 4. Enregistrer le serveur après l'avoir vérifié

```bash
ssh-keyscan -p 2297 -t ed25519 $HOTE > contexte/known_hosts
ssh-keygen -lf contexte/known_hosts
docker exec essai-git ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```text
256 SHA256:Cxw/79mJFgcGQf92ziCQnfQCwGIFPvX1zGFrSIICIzE [10.10.120.11]:2297 (ED25519)
256 SHA256:Cxw/79mJFgcGQf92ziCQnfQCwGIFPvX1zGFrSIICIzE root@85c30e1c90e1 (ED25519)
```

`ssh-keyscan` lit la clé publique du serveur. Les deux empreintes `SHA256:` doivent être identiques : la seconde est lue directement sur le serveur.

## 📥 5. Cloner

```bash
docker build -q --ssh default --build-arg DEPOT_HOTE=$HOTE -t essai-agent:1 contexte
docker run --rm essai-agent:1
```

```text
sha256:b67d95915f73...
bibliotheque-2.4
```

`--ssh default` prête votre agent au build.

## 🔎 6. Vérifier que la clé n'est pas dans l'image

```bash
docker run --rm essai-agent:1 ls -a /root/.ssh
```

```text
.
..
known_hosts
```

Seul `known_hosts` est là. Aucune clé privée.

## 🚪 7. Oublier --ssh

```bash
docker build --progress=plain --no-cache --build-arg DEPOT_HOTE=$HOTE -t essai-agent:2 contexte
```

```text
ERROR: failed to build: failed to solve: unset ssh forward key default
```

BuildKit refuse avant même le clone. `--no-cache` est nécessaire ici : sinon il réutiliserait le résultat précédent.

## 🧹 Nettoyage

```bash
eval "$(ssh-agent -k)"
docker rm -f essai-git
docker rmi essai-agent:1
cd
rm -rf essai-agent
```

L'agent est arrêté, le serveur, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : une image fonctionne, mais une de ses couches contient la clé privée.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge buildkit-cloner-par-l-agent-ssh
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check buildkit-cloner-par-l-agent-ssh
```
