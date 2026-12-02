# Faire signer un clone par l'agent SSH pendant le build

La leçon montre comment cloner un dépôt Git privé pendant un build sans
donner la clé privée au build. Un agent SSH garde la clé sur la machine,
BuildKit transmet sa socket à une seule étape avec `--mount=type=ssh`, et `git`
y fait signer sa connexion. Ce cours vous fait charger une clé dans un agent,
voir la socket dans l'étape qui la monte, vérifier la clé d'un serveur avant de
lui faire confiance, puis prouver qu'aucune clé n'entre dans l'image.

Vous travaillez dans `~/essai-agent`, avec un serveur Git de test nommé
`essai-git`, une clé `cle-essai` et des images `essai-agent:*`. Le challenge
porte sur un autre serveur, une autre clé et un autre dépôt : vous le ferez
seul, à la fin.

Page associée : [BuildKit : secrets de build et accès privé](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/build/buildkit/).

## 🔧 Avant de commencer

Lancez le lab :

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

Vous êtes maintenant connecté à `docker.lab`, une Debian 13 où le moteur
Docker tourne. Créez le répertoire d'essai, puis rangez l'image de base et
l'adresse de la machine dans deux variables. **Gardez le même terminal jusqu'au
nettoyage** : les variables, et l'agent SSH que vous allez lancer, n'existent
que dans lui.

```bash
mkdir -p ~/essai-agent/hote ~/essai-agent/contexte && cd ~/essai-agent
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
HOTE=$(hostname -I | awk '{print $1}')
echo "$HOTE"
```

```text
10.10.120.11
```

`HOTE` est l'adresse de la VM sur le réseau du lab. Le build la recevra pour
joindre le serveur Git, qui publie son port sur la VM.

Les sorties de ce cours ont été relevées sur cette machine le 2 décembre
2026, avec Docker Engine 29.9.2 et Buildx 0.38.1. L'adresse de la VM, les
empreintes des clés et les identifiants d'images changent d'un lancement à
l'autre.

## 🔑 Exercice 1 : charger une clé dans un agent, et lancer un serveur qui n'accepte qu'elle

Fabriquez une clé jetable, sans phrase de passe, puis lancez un agent SSH et
chargez-y la clé. `eval` applique au shell les variables que `ssh-agent`
affiche, dont `SSH_AUTH_SOCK`, le chemin de la socket de l'agent :

```bash
ssh-keygen -q -t ed25519 -N '' -C essai-agent -f cle-essai
eval "$(ssh-agent -s)"
ssh-add cle-essai
ssh-add -l
```

```text
Agent pid 4336
Identity added: cle-essai (essai-agent)
256 SHA256:pBHUvj8QtT0qnHM2eZubs/1k20lORTKf1ddBtHokU28 essai-agent (ED25519)
```

`ssh-add -l` liste l'empreinte de la clé, suivie de son commentaire
`essai-agent`. À partir de là, l'agent signe les connexions à la place de
quiconque lui parle par la socket, sans jamais rendre la clé.

Lancez maintenant le serveur Git de test. Le script `depot-git.sh`, posé par le
lab, installe OpenSSH et Git dans un conteneur Alpine, autorise la seule clé
publique `hote/autorisee.pub`, et crée le dépôt `bibliotheque` avec un fichier
`version.txt`. La boucle attend au plus 30 secondes que le serveur réponde :

```bash
cp cle-essai.pub hote/autorisee.pub
docker run -d --quiet --name essai-git \
  -e PORT=2297 -e DEPOT=bibliotheque -e FICHIER=version.txt -e CONTENU=bibliotheque-2.4 \
  -p 2297:2297 -v ~/essai-agent/hote:/hote:ro \
  -v /opt/lab-buildkit-agent/depot-git.sh:/depot-git.sh:ro \
  "$ALPINE" sh /depot-git.sh > /dev/null
for i in $(seq 1 30); do ssh-keyscan -p 2297 -t ed25519 "$HOTE" 2>/dev/null | grep -q ssh-ed25519 && break; sleep 1; done
docker logs essai-git 2>&1 | grep 'Server listening'
```

```text
Server listening on 0.0.0.0 port 2297.
Server listening on :: port 2297.
```

Le journal du serveur dit que `sshd` écoute sur le port 2297.

## 🔌 Exercice 2 : la socket de l'agent n'existe que dans l'étape qui la monte

Écrivez un Dockerfile dont une étape monte l'agent et lui demande ses clés,
et dont l'étape suivante, sans montage, cherche la socket. Construisez-le avec
`--ssh default`, qui transmet au build l'agent désigné par votre
`SSH_AUTH_SOCK` :

```bash
cat > Dockerfile.socket <<EOF
FROM $ALPINE
RUN apk add --no-cache openssh-client
RUN --mount=type=ssh ssh-add -l
RUN echo "socket=\${SSH_AUTH_SOCK:-absente}"
EOF
docker build --no-cache --progress=plain --ssh default \
  -f Dockerfile.socket -t essai-agent:socket . 2>&1 | grep -E '\(ED25519\)$|[0-9] socket='
```

```text
#6 0.243 256 SHA256:pBHUvj8QtT0qnHM2eZubs/1k20lORTKf1ddBtHokU28 essai-agent (ED25519)
#7 0.193 socket=absente
```

La première ligne vient de l'étape qui monte l'agent : elle voit la clé
`essai-agent`, que vous avez chargée sur la VM. La seconde vient de l'étape
suivante : pour elle, la socket n'existe pas (`absente`). BuildKit prête l'agent à une
seule instruction, et la clé elle-même ne quitte jamais la VM.

## 🔍 Exercice 3 : vérifier la clé du serveur avant de lui faire confiance

Écrivez dans `contexte/` un Dockerfile qui clone le dépôt `bibliotheque`. Il
copie un fichier `known_hosts`, où SSH cherche la clé publique des serveurs
qu'il connaît. Commencez avec un fichier vide :

```bash
cat > contexte/Dockerfile <<'EOF'
# syntax=docker/dockerfile:1@sha256:4edf897a3ffa55b89f906fc8cc78afdb3f1834cc9c7083565e611a8a7d5fe99e
ARG ALPINE
FROM ${ALPINE}
ARG DEPOT_HOTE
RUN apk add --no-cache git openssh-client
COPY known_hosts /root/.ssh/known_hosts
RUN --mount=type=ssh,required=true \
    git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque
CMD ["cat", "/bibliotheque/version.txt"]
EOF
: > contexte/known_hosts
docker build --progress=plain --ssh default --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:clone contexte 2>&1 | grep -E '^#[0-9]+ [0-9.]+ (Host key|fatal)'
```

```text
#10 0.198 Host key verification failed.
#10 0.198 fatal: Could not read from remote repository.
```

L'agent a bien été transmis, mais SSH refuse de se connecter à un serveur
qu'il ne connaît pas. C'est voulu : sans cette vérification, n'importe quelle
machine qui se fait passer pour le serveur recevrait votre connexion.

Relevez la clé que le serveur présente, puis comparez son empreinte à celle de
la clé que le serveur détient réellement. `ssh-keygen -lf` affiche l'empreinte
d'une clé ou d'une ligne `known_hosts` :

```bash
ssh-keyscan -p 2297 -t ed25519 "$HOTE" 2>/dev/null > contexte/known_hosts
ssh-keygen -lf contexte/known_hosts
docker exec essai-git ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```text
256 SHA256:AUYmA0KIxxwUwU7zvPA8SA7VTS9y6D4XB1VMlX6Lhws [10.10.120.11]:2297 (ED25519)
256 SHA256:AUYmA0KIxxwUwU7zvPA8SA7VTS9y6D4XB1VMlX6Lhws root@c9846dabadf1 (ED25519)
```

Les deux empreintes `SHA256:` sont identiques : la ligne relevée par
`ssh-keyscan` est bien celle du serveur. Avec un vrai hébergeur, la seconde
empreinte vient de sa documentation, et c'est elle qui fait foi. Reconstruisez :

```bash
docker build -q --ssh default --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:clone contexte > /dev/null
docker run --rm essai-agent:clone
```

```text
bibliotheque-2.4
```

Le clone a réussi, signé par l'agent, et l'image affiche le contenu de
`version.txt`.

## 🧪 Exercice 4 : prouver qu'aucune clé n'est entrée dans l'image

Une clé privée OpenSSH est un texte encodé en base64. Prenez une ligne du
milieu de `cle-essai` : elle est unique à cette clé, et aucun binaire de
l'image ne la contient. Exportez l'image, puis cherchez cette ligne dans
chaque blob, décompressé avec `zcat -f` comme dans la leçon :

```bash
LIGNE=$(sed -n 3p cle-essai)
docker save essai-agent:clone -o clone.tar
mkdir -p ex && tar -xf clone.tar -C ex
total=0
for f in ex/blobs/sha256/*; do
  n=$(zcat -f "$f" 2>/dev/null | grep -a -c -F -- "$LIGNE")
  total=$((total + n))
done
echo "blobs=$(ls ex/blobs/sha256 | wc -l) occurrences=$total"
docker history --no-trunc essai-agent:clone | grep -c 'essai-agent'
docker image inspect essai-agent:clone --format '{{json .Config.Env}}'
```

```text
blobs=10 occurrences=0
0
["PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"]
```

Aucune occurrence de la clé dans les blobs, aucune trace du commentaire
`essai-agent` dans l'historique, et pas de `SSH_AUTH_SOCK` dans
l'environnement de l'image. Le fichier `/root/.ssh/known_hosts` est bien dans
une couche, mais il ne porte que la clé publique du serveur, qui n'est pas un
secret.

## 🚫 Exercice 5 : exiger l'agent, et voir ce que le cache masque

Le montage de l'exercice 3 porte `required=true`. Construisez sans `--ssh`, et
sans cache pour que l'étape soit vraiment jouée :

```bash
docker build --no-cache --progress=plain --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:sans contexte 2>&1 | grep ERROR
```

```text
#10 ERROR: unset ssh forward key default
ERROR: failed to build: failed to solve: unset ssh forward key default
```

BuildKit refuse de lancer l'étape et nomme ce qui manque : la clé
d'agent `default`. Sans `required=true`, l'étape aurait démarré, et l'échec
serait venu plus tard, de `git`, avec un message qui ne parle pas de l'agent.

Relancez maintenant la même commande, sans `--no-cache` :

```bash
docker build --progress=plain --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:sans contexte 2>&1 | grep -E 'CACHED|ERROR' | tail -2
```

```text
#9 CACHED
#10 CACHED
```

Le build réussit sans agent : l'étape du clone sort `CACHED`, du build réussi
de l'exercice 3, et `required=true` n'est pas vérifié sur une étape qui n'est
pas jouée. Un build qui doit prouver qu'il dépend de l'agent se lance donc
avec `--no-cache`.

## 🧹 Nettoyage

Arrêtez l'agent, retirez le serveur de test et les images, puis supprimez les
fichiers un par un : `rmdir` refuse un répertoire qui n'est pas vide, ce qui
vous prévient si un fichier a échappé au nettoyage. `ssh-agent -k` affiche des
commandes `unset` que seul `eval` applique.

```bash
eval "$(ssh-agent -k)"
docker rm -f essai-git
docker image rm essai-agent:socket essai-agent:clone essai-agent:sans
cd ~/essai-agent
rm -f ex/blobs/sha256/* ex/index.json ex/manifest.json ex/oci-layout
rmdir ex/blobs/sha256 ex/blobs ex
rm -f contexte/Dockerfile contexte/known_hosts hote/autorisee.pub
rmdir contexte hote
rm -f cle-essai cle-essai.pub Dockerfile.socket clone.tar
cd ~ && rmdir ~/essai-agent
```

```text
Agent pid 4336 killed
essai-git
Untagged: essai-agent:socket
Deleted: sha256:5485b031d8c6f2d13a1738deef372ed6c3e1df4482dcf10296460ab40fca0698
Untagged: essai-agent:clone
Deleted: sha256:11ce42b07dcbf08b6155eb7dfdada7c7c0802d88288cce85207d4c20ffdea8f7
Untagged: essai-agent:sans
Deleted: sha256:d6ec86cfb5758f42fd0c9a17618633e7358717a559f8663a04066696bff348f4
```

Revenez sur votre poste, puis contrôlez que le lab est revenu à son état de
départ :

```bash
exit
dsoxlab check
```

Le score vaut 0 : vous n'avez pas encore touché au challenge.

## 🎯 Le challenge

Lisez l'énoncé dans [challenge/README.fr.md](challenge/README.fr.md), puis
faites-le seul, sans revenir aux commandes de ce cours.
