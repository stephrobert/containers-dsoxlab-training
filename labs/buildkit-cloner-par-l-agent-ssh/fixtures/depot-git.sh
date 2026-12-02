#!/bin/sh
# Serveur Git privé du lab buildkit-cloner-par-l-agent-ssh, joué DANS un
# conteneur alpine. Il n'accepte qu'une clé publique, /hote/autorisee.pub, et
# sert le dépôt nu /srv/git/$DEPOT.git par SSH sur le port $PORT. Le dépôt
# contient un fichier, $FICHIER, dont le contenu est $CONTENU.
#
# Le challenge et le cours lancent chacun le leur, avec leurs propres valeurs.
# Si /hote/ssh_host_ed25519_key existe, c'est la clé d'hôte du serveur : elle
# ne change pas quand le conteneur redémarre. Sinon, le serveur en génère une.
# Le dépôt n'est créé qu'au premier démarrage : un redémarrage garde son contenu.
set -eu
: "${PORT:?}" "${DEPOT:?}" "${FICHIER:?}" "${CONTENU:?}"
apk add --no-cache openssh git >/dev/null
id git >/dev/null 2>&1 || adduser -D git
sed -i 's/^git:!/git:*/' /etc/shadow
mkdir -p /home/git/.ssh /srv/git
cp /hote/autorisee.pub /home/git/.ssh/authorized_keys
chmod 700 /home/git/.ssh
chmod 600 /home/git/.ssh/authorized_keys
if ! test -d "/srv/git/$DEPOT.git"; then
  git init -q --bare "/srv/git/$DEPOT.git"
  git clone -q "/srv/git/$DEPOT.git" /tmp/w
  cd /tmp/w
  git config user.email depot@lab.invalid
  git config user.name depot
  printf '%s\n' "$CONTENU" > "$FICHIER"
  git add "$FICHIER"
  git commit -qm "version initiale"
  git push -q origin HEAD:master
  cd /
  rm -rf /tmp/w
fi
chown -R git:git /home/git /srv/git
if test -f /hote/ssh_host_ed25519_key; then
  cp /hote/ssh_host_ed25519_key /etc/ssh/ssh_host_ed25519_key
  chmod 600 /etc/ssh/ssh_host_ed25519_key
else
  test -f /etc/ssh/ssh_host_ed25519_key || ssh-keygen -q -t ed25519 -N '' -f /etc/ssh/ssh_host_ed25519_key
fi
exec /usr/sbin/sshd -D -e -p "$PORT" -h /etc/ssh/ssh_host_ed25519_key
