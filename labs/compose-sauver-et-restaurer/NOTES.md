# compose-sauver-et-restaurer : relever une stack depuis ses sauvegardes

## Ce que ce lab apprend

Qu'une sauvegarde ne vaut que si elle se relit en entier, et qu'une restauration
suit un ordre. Le cours montre cinq sauvegardes qui ont l'air bonnes. Le
challenge reprend ces gestes dans la situation inverse : la stack est perdue, et
il ne reste que les sauvegardes de nuit.

## Ce que le setup pose

Il monte l'herbier (base PostgreSQL avec un rôle `lecteur`, vitrine nginx,
volume de planches avec un fichier caché `.inventaire`), puis prend :

| Fichier | Particularité |
| --- | --- |
| `base-lundi.dump` | complet, `pg_dump -Fc` |
| `base-mardi.dump` | une ligne de plus, puis coupé de 48 octets |
| `roles.sql` | `pg_dumpall --roles-only` |
| `planches.tar.gz` | `tar cz -C <volume> .` |
| `config.tar.gz` | le dossier `herbier/` |

Puis il détruit la stack (`down -v`, répertoire retiré).

Le setup **exige** que `pg_restore --list` accepte le dump de mardi et que
`pg_restore -f /dev/null` le refuse. Mesuré le 2026-12-03 sur PostgreSQL 18.6 :
coupé de 64 octets, `--list` rend 0 et `-f /dev/null` rend 1 (`could not read
from input file: end of file`). Si une version de PostgreSQL range son fichier
autrement, le setup échoue au lieu de poser un piège qui n'en est plus un.

L'empreinte attendue est celle du dump de **lundi**, mesurée dans un serveur
jetable avant la destruction de la stack.

## Les cinq contrôles

1. la stack `herbier` tourne et répond sur 18530 ;
2. l'empreinte de `specimens` (compte et md5 du contenu ordonné) égale celle de
   lundi ;
3. le rôle `lecteur` existe et lit `specimens` : il faut jouer `roles.sql`
   **avant** `pg_restore` ;
4. le volume monté par la vitrine porte les planches de l'archive, fichier caché
   compris, et la planche témoin est servie ;
5. un fichier de `sauvegardes/` se relit en entier dans un conteneur PostgreSQL
   sans réseau, contient la valeur témoin de lundi, et n'est pas une copie d'un
   dump de nuit.

Les valeurs témoins sont tirées au sort à chaque passage.

## Fausses solutions jouées

| Faute | Contrôles refusés |
| --- | --- |
| restaurer le dump de mardi | 2, 3 et 5 (la restauration s'arrête avant les droits) |
| jouer `roles.sql` après `pg_restore` | 3 |
| oublier les planches | 4 |
| copier `base-lundi.dump` dans `sauvegardes/` | 5 |

## Les images

Le setup note dans `/var/tmp/dsoxlab-compose-sauver-et-restaurer.socle-a-rendre`
les images absentes au départ. Le nettoyage les retire, après les conteneurs qui
les utilisent, et ne touche pas aux autres.

## Ce que le lab ne mesure pas

Les commandes tapées, le nom du fichier de la sauvegarde finale, l'endroit où la
configuration est extraite. Le transfert vers une autre machine non plus : la
leçon le cite sans l'enseigner.
