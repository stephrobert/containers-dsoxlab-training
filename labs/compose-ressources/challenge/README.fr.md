# Un traitement de nuit ne doit pas étouffer le guichet

Sur `docker.lab`, la stack `dsoxlab-ressources` tourne déjà, déclarée dans
`/opt/lab-compose-resources/compose.yaml`. Elle a deux services, tous deux sur
l'image Alpine épinglée avec `sleep infinity`, et **aucune limite** :

- `guichet` répond aux utilisateurs ;
- `traitement` est un traitement de nuit, qui peut prendre toute la machine.

## Mission

Modifiez ce fichier, sans changer le nom du projet, les images ni les commandes,
et sans montage, privilège ni namespace cgroup de l'hôte :

- `traitement` : mémoire limitée à **192 Mio**, au plus **32 processus**, et un
  **quota** de processeur d'**un quart de cœur** (pas un poids relatif) ;
- `guichet` : mémoire limitée à **96 Mio**, et **aucun quota** de processeur.
  Il doit garder tout le processeur dont il a besoin.

Puis recréez la stack depuis le fichier. Les limites doivent venir de la
déclaration : un `docker update` ne survit pas à la recréation.

## Ce que vérifient les contrôles

Ils lisent ce que le noyau applique, dans `/sys/fs/cgroup` de chaque conteneur,
et pas seulement ce que Docker affiche. Ils lancent une boucle active de trois
secondes dans `traitement` et exigent que le noyau la bride. Puis ils recréent
les deux services et relisent les limites.

L'énoncé est aussi déposé dans `/opt/MISSION.md`.
