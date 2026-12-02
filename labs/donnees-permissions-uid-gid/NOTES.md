# donnees-permissions-uid-gid : des droits qui tiennent

## Ce que ce lab éprouve

Qu'on sait corriger les droits d'un **bind mount** sur des conteneurs qui
tournent, sans les recréer, quand deux écrivains n'ont pas le même groupe
primaire.

Le cours et la leçon `droits-sur-un-volume` corrigent un **volume nommé**
depuis un conteneur root jetable, puis recréent les conteneurs avec `--user`.
Le challenge les reprenait tels quels jusqu'au 2026-12-02 (commande du site,
lot 5). Il fait désormais transposer trois autres passages de la leçon :

- un bind mount se corrige sur l'hôte, à chaud (section « Où poser la
  correction ») ;
- le setgid devient décisif dès qu'un écrivain arrive avec un autre groupe
  primaire, ici par `--group-add` (section « Ce que le bit setgid change ») ;
- modifier un fichier existant dépend du mode de ce fichier, pas du répertoire
  (section « Le piège suivant »).

## Les trois conteneurs

| Conteneur | `--user` | Rôle |
| --- | --- | --- |
| `collecte` | `2101:4200` | groupe commun en groupe primaire |
| `controle` | `2202:2202` + `--group-add 4200` | groupe commun en supplémentaire : sans setgid, crée en `2202:2202` |
| `visiteur` | `2303:2303` | hors du groupe : le témoin qui refuse un `777` |

Tous montent `/srv/echanges` sur `/echanges`. Le registre
`/srv/echanges/registre.log` existe en `0:0 0644`, avec un jeton tiré au sort
en première ligne.

## Les fausses solutions et le contrôle qui les refuse

| Fausse solution | Contrôle rouge |
| --- | --- |
| `chmod 777` ou `2777` | 4 (`visiteur` écrit) |
| `chgrp 4200` + `chmod 775`, sans setgid | 2 (`2202:2202`) |
| `chown 2101` sur le répertoire | 2 et 4 |
| conteneur recréé (root, autre `--user`) | tous, par les identifiants relevés |
| registre supprimé puis recréé | 3, par le jeton relevé |
| registre en `666` | 4 |

Ces triches sont à jouer à chaque réattestation, en plus du cycle 0, 100, 0.
