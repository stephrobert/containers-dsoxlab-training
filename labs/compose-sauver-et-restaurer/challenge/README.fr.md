# Remettre l'herbier en service depuis ses sauvegardes de nuit

Le conservatoire botanique range son herbier numérique dans une stack Compose
`herbier` : une base PostgreSQL qui tient le catalogue des `specimens`, et une
vitrine nginx qui sert les planches scannées.

Cette nuit, la machine qui portait la stack a été perdue. Conteneurs, volumes et
configuration ont disparu. Il reste les sauvegardes de nuit, et une remarque de
l'équipe : le disque des sauvegardes s'est rempli une nuit cette semaine.

## L'état de départ

Tout est dans `/opt/lab-sauver-restaurer/nuit`, en 0700 :

| Fichier | Contenu | Format |
| --- | --- | --- |
| `base-lundi.dump` | la base `herbier`, sauvegardée lundi | format personnalisé de `pg_dump -Fc` |
| `base-mardi.dump` | la base `herbier`, sauvegardée mardi | format personnalisé de `pg_dump -Fc` |
| `roles.sql` | les rôles du serveur PostgreSQL | SQL texte, produit par `pg_dumpall --roles-only` |
| `planches.tar.gz` | le contenu du volume `planches` | tar gzip, pris à la racine du volume (`tar cz -C <volume> .`) |
| `config.tar.gz` | le dossier `herbier/` : `compose.yaml`, `.env`, `vitrine/`, `secrets/` | tar gzip, pris depuis `/opt/lab-sauver-restaurer` |

Les dumps ne contiennent pas les rôles : un rôle appartient au serveur, pas à la
base.

`/opt/lab-sauver-restaurer/sauvegardes` est vide, en 0700.

## Ce qui est demandé

1. **Relever** la stack `herbier` depuis sa configuration. Elle sert ses
   planches sur `http://127.0.0.1:18530/`.
2. **Rendre la base** de la dernière sauvegarde **complète**, avec le droit de
   lecture du rôle `lecteur` sur la table `specimens`.
3. **Rendre toutes les planches** au volume que sert la vitrine.
4. **Sauvegarder la reprise** dans `/opt/lab-sauver-restaurer/sauvegardes`, au
   format `pg_dump -Fc`, et vérifier que ce fichier se relit en entier.

L'énoncé est aussi sur la machine, dans `/opt/lab-sauver-restaurer/MISSION.md`.

## Comment c'est vérifié

Cinq contrôles de poids égal. Ils portent sur ce que la stack sert, pas sur les
commandes tapées.

1. La stack `herbier` fait tourner `depot` et `vitrine`, et
   `http://127.0.0.1:18530/` répond.
2. Le contenu de `specimens` est celui de la dernière sauvegarde complète. La
   comparaison porte sur une empreinte du contenu, pas sur le nombre de lignes.
3. Le rôle `lecteur` existe et peut lire `specimens`.
4. Le volume monté par la vitrine porte toutes les planches de l'archive, octet
   pour octet, et la planche témoin est servie sur le port 18530.
5. Un fichier de `sauvegardes/` est un dump `pg_dump -Fc` de la stack relevée,
   qui se relit en entier dans un conteneur PostgreSQL à part. Une copie d'un
   dump de nuit ne compte pas.

Quatre indices, du plus vague au plus explicite. Ils coûtent des points :

```bash
dsoxlab hint compose-sauver-et-restaurer
```
