# Les raccordements réseau forment une frontière mesurable

Le setup construit trois services HTTP depuis Alpine épinglée avec `busybox-extras` :
un guichet qui relaie deux chemins, et deux services, `stock` et `tarifs`, qui
servent chacun une valeur tirée au hasard. Les tests inspectent les raccordements
réels aux bridges, leur caractère interne et les publications de ports. Un essai
avec des valeurs aléatoires prouve les deux chemins guichet vers service.

L'isolement se teste entre voisins, avec un témoin : le guichet joint les deux
services, tandis que `stock` et `tarifs` échouent l'un vers l'autre par nom DNS et
par IP directe. L'absence de sortie se lit dans `ip route` : aucune route par
défaut dans `stock` ni `tarifs`, une route par défaut dans le guichet. L'essai
d'isolement est répété après recréation des trois conteneurs, pour refuser une
modification réseau manuelle et passagère.

`PortBindings` garde un port déclaré même quand Docker ne le publie pas, ce qui
arrive à un service dont tous les réseaux sont internes (mesuré sur Docker
29.9.2). Le test de publication interroge donc aussi le port.

Le nettoyage retire uniquement les ressources du projet, les images étiquetées
du lab et Alpine si le lab l'a tirée.
