# Deux services, deux clés, et une rotation qui garde son retour arrière

L'image `dsoxlab-compose-secret:agent` est prête sur `docker.lab`. Au démarrage,
elle lit `/run/secrets/cle`, écrit seulement son SHA-256 dans `/tmp/fingerprint`,
puis reste démarrée. Elle ne relit jamais la clé ensuite. Aucun conteneur ne
tourne.

Le coffre `/opt/lab-compose-secret/coffre/` contient trois clés pédagogiques :

- `sauvegarde.txt`, la clé du service de sauvegarde ;
- `export.txt`, la clé actuelle du service d'export ;
- `export-2.txt`, la clé qui doit la remplacer.

## Mission

Écrivez `/opt/lab-compose-secret/compose.yaml`, projet `dsoxlab-compose-secrets`.
Lancez deux services, `sauvegarde` et `export`, tous deux avec l'image et la
commande fournies.

- Chaque service lit **sa** clé dans `/run/secrets/cle`, en lecture seule, et
  ne voit pas celle de l'autre. Déclarez les clés comme secrets Compose de type
  fichier, au premier niveau.
- `sauvegarde` consomme `coffre/sauvegarde.txt`.
- `export` consomme la clé suivante, `coffre/export-2.txt`. Faites ce changement
  dans la déclaration. Ne réécrivez, ne renommez et ne supprimez aucun fichier
  du coffre : `export.txt` doit rester intact, c'est le retour arrière si la
  nouvelle clé pose problème.

Aucun service n'a d'autre montage. N'utilisez ni variable d'environnement, ni
copie dans une image, ni remplacement de la commande. Aucune clé ne doit se lire
dans les métadonnées des conteneurs, la configuration rendue par Compose, les
journaux ou le système de fichiers exporté d'un conteneur.

La déclaration doit recréer les deux services sans construction ni
téléchargement, et chacun doit relire la bonne clé à son démarrage.

Les secrets de type fichier de Compose sont des fichiers de l'hôte montés dans
le conteneur, pas un stockage chiffré. Root sur l'hôte et les membres du groupe
`docker` peuvent toujours les lire.

L'énoncé est aussi déposé dans `/opt/MISSION.md`.
