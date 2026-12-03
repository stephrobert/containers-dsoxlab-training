# compose-profils-et-variantes

**Public :** l'apprenant.

Un fichier de base, deux surcharges : la recette et la production. Ce lab fait
dériver sans recopier, et lire la configuration effective plutôt que le fichier
d'entrée.

## Ce que vous saurez faire

- Dériver deux variantes d'un même fichier de base, sans jamais le modifier.
- N'écrire dans une variante que ce qui diffère de la base.
- Tenir un service optionnel hors de la résolution par un profil, et le faire
  apparaître à la demande.

## Comment c'est noté

Quatre contrôles de poids égal, chacun sur ce que l'apprenant a écrit :

1. la recette, lancée dans un projet à part, répond `palier=recette` sur le port
   18085 ;
2. la production tourne dans `dsoxlab-variantes` et répond `palier=production`
   sur le port 18086, sans publier le port de recette ;
3. `sauvegarde` n'apparaît qu'avec `--profile sauvegarde` sur la production, et
   jamais dans la recette ;
4. le fichier de base est intact (empreinte relevée au setup), et aucune
   variante ne redéclare l'image, la commande ou le point d'entrée de `app`.

Le fichier de base pose `PALIER=base` et ne publie aucun port : une variante
vide ne rapporte rien.

## Ce que le lab impose

La dérivation par surcharge : `-f compose.yaml -f compose.<variante>.yaml`.
C'est la forme que la leçon enseigne, et celle que les contrôles résolvent.
