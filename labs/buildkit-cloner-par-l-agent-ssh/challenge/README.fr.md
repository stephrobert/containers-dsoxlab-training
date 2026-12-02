# La clé du dépôt voyage avec l'image

Sur `docker.lab`, un serveur Git privé tourne dans le conteneur
`dsoxlab-agent-depot`. Il écoute sur le port `2298` de la VM et sert le dépôt
`ssh://git@<adresse-de-docker.lab>:2298/srv/git/outils.git`. Il n'accepte
qu'une clé, `/opt/lab-buildkit-agent/cle-depot`, qui vous appartient.

Le contexte `/opt/lab-buildkit-agent/appli` construit une image qui clone ce
dépôt et affiche son fichier `module.txt`. Pour s'authentifier, son Dockerfile
copie la clé dans l'image, puis l'efface. L'image fonctionne, mais
la couche du `COPY` porte toujours la clé privée.

## Mission

Corrigez le Dockerfile et construisez `dsoxlab-agent:finale`.

- `docker run --rm dsoxlab-agent:finale` affiche le contenu de `module.txt`.
- Le clone est signé par un agent SSH de la VM, passé au build : aucune clé
  privée ne se trouve dans les couches, l'historique ou la configuration de
  l'image.
- Le contexte `appli` ne contient plus de clé privée. La clé reste dans
  `/opt/lab-buildkit-agent/cle-depot`.
- Un build lancé sans `--ssh` et sans cache échoue avant le clone, avec un
  message de BuildKit qui nomme l'agent manquant.

Passez l'adresse de la VM en argument de build `DEPOT_HOTE`. Le fichier
`appli/known_hosts` porte déjà la clé publique du serveur, relevée par le setup
sur le serveur lui-même : vous n'avez pas besoin de `ssh-keyscan`.

Le serveur et son dépôt sont le banc de mesure : ne les modifiez pas.

## Comment c'est vérifié

Les contrôles lancent votre image, puis cherchent la clé privée dans chaque
couche décompressée, dans l'historique et dans le contexte. Ils changent
ensuite le contenu du dépôt et reconstruisent une copie de votre contexte, sans
cache, avec la clé chargée dans un agent : l'image doit afficher le nouveau
contenu. Ils reconstruisent enfin sans `--ssh`, et attendent le refus de
BuildKit. Le dépôt est remis dans son état après les essais.
