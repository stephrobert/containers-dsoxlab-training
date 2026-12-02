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

Jouées sur `docker.lab` le 2026-12-02, chacune sur un tirage neuf, le reste de
la solution étant juste :

| Fausse solution | Contrôles rouges | Note |
| --- | --- | --- |
| `chgrp 4200` + `chmod 2777` | 4 (`visiteur` écrit) | 75 |
| `chmod 777` sans `chgrp` | 2 et 4 | 50 |
| `chgrp 4200` + `chmod 775`, sans setgid | 2 (`2202:2202`) | 75 |
| `chown 2101` + `chmod 2775` sur le répertoire | 2 et 4 | 50 |
| `collecte` recréé avec le même `--user` | 1 et 3, par l'identifiant relevé | 50 |
| registre supprimé puis recréé en `4200 0664` | 3, par le jeton relevé | 75 |
| registre en `666`, laissé à root | 4 | 75 |

Non joué : la recréation de `controle` ou de `visiteur`.

Ces triches sont à jouer à chaque réattestation, en plus du cycle 0, 100, 0.
