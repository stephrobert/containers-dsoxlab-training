# Deux services, deux budgets

La stack est fournie et démarrée sans limites. Quatre contrôles lisent ce que le
noyau applique dans `/sys/fs/cgroup` de chaque conteneur :

1. `traitement` : 192 Mio de mémoire et 32 processus, dans Docker et le cgroup ;
2. `traitement` : un quota d'un quart de cœur, qui bride réellement une boucle
   active de trois secondes (`nr_throttled` augmente) ;
3. `guichet` : 96 Mio de mémoire, et `cpu.max` qui commence par `max` ;
4. après `up -d --force-recreate`, deux conteneurs neufs et les mêmes limites.

Le setup exige cgroup v2 ; un hôte incompatible échoue plutôt que skipper.
Aucun OOM ni épuisement de processus n'est provoqué.

Le challenge reprend les gestes de la leçon (poser les clés, lire le cgroup,
brider, recréer) dans une autre situation : deux services aux besoins opposés,
et une stack existante à modifier plutôt qu'un fichier à écrire.
