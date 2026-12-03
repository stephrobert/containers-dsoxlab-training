# Une recette et une production tirées du même fichier

## La situation

Dans `/opt/lab-variantes`, sur `docker.lab`, un fichier de base `compose.yaml`
déclare un service `app`. Son image répond `palier=` suivi de la variable
d'environnement `PALIER`. Le fichier de base pose `PALIER=base` et ne publie
**aucun** port.

L'équipe veut deux variantes de ce fichier, sans le recopier ni le modifier : une
pour la **recette**, une pour la **production**. La production a en plus un
service de sauvegarde, qu'on ne lance qu'à la demande.

## Mission

Chaque variante est un fichier qui s'ajoute au fichier de base, et se lance avec
`docker compose -f compose.yaml -f compose.<variante>.yaml`. **Ne modifiez pas
`compose.yaml`**, et ne redéclarez dans les variantes ni l'image ni la commande
de `app` : elles viennent du fichier de base.

1. **`compose.recette.yaml`** : `app` reçoit `PALIER=recette` et publie son port
   `8080` sur `127.0.0.1:18085`.
2. **`compose.production.yaml`** : `app` reçoit `PALIER=production` et publie
   son port `8080` sur `127.0.0.1:18086`. Elle déclare aussi un service
   **`sauvegarde`**, avec la même image que `app`, qui n'existe que sous le
   profil **`sauvegarde`**.
3. Laissez la **production** en service, dans le projet Compose
   `dsoxlab-variantes`.

## Ce que vérifient les contrôles

Ils lisent la configuration effective de chaque variante, puis le service qui
répond :

- la recette, lancée dans un projet à part, répond `palier=recette` sur le
  port 18085 ;
- la production tourne et répond `palier=production` sur le port 18086 ;
- `sauvegarde` apparaît avec `--profile sauvegarde` sur la production, et
  nulle part ailleurs ;
- le fichier de base est intact, et aucune variante ne recopie l'image ou la
  commande de `app`.

L'énoncé est aussi déposé dans `/opt/lab-variantes/MISSION.md`.
