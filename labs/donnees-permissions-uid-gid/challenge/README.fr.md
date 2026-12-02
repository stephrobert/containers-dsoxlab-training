# Un dépôt partagé sur l'hôte, sans recréer personne

## La situation

Deux services échangent des fichiers par un répertoire de l'hôte,
`/srv/echanges`, monté dans leurs conteneurs. Le répertoire a été créé avec
`sudo` : il appartient à root, et aucun des deux n'y écrit. Les conteneurs
tournent et portent un état qu'on ne veut pas perdre : **pas question de les
supprimer ni de les recréer**.

Les deux services ne viennent pas de la même équipe, et leurs images non plus.
L'un a le groupe commun en groupe primaire. L'autre l'a reçu par
`--group-add`, et garde son propre groupe primaire.

## Ce qui est demandé

Sur `docker.lab`, une Debian 13 jetable, moteur en service. Trois conteneurs
**tournent déjà** et montent `/srv/echanges` sur `/echanges` :

```text
collecte   uid 2101, groupe primaire 4200
controle   uid 2202, groupe primaire 2202, groupe supplémentaire 4200
visiteur   uid 2303, groupe primaire 2303, hors du groupe 4200
```

Le répertoire est en `0:0` et `755`. Le registre `/srv/echanges/registre.log`
existe déjà, en `0:0` et `0644`, et son contenu compte. L'énoncé est aussi
déposé dans `/opt/MISSION.md`.

### 1. `collecte` crée des fichiers dans le dépôt

Un fichier que `collecte` écrit dans `/echanges` doit être créé.

### 2. Ce que `controle` crée porte le groupe commun

`controle` doit créer des fichiers dans `/echanges`, et ces fichiers doivent
porter le groupe `4200`. Un fichier au groupe `2202` serait un fichier que
`collecte` ne peut pas reprendre.

### 3. Le registre se modifie en place

`collecte` et `controle` doivent chacun pouvoir ajouter une ligne à
`/echanges/registre.log`. Le registre ne doit pas être supprimé ni recréé :
sa première ligne est relevée.

### 4. Le dépôt nomme qui écrit

`/srv/echanges` doit appartenir au groupe `4200` et lui donner l'écriture.
`visiteur` ne doit écrire ni dans le répertoire ni dans le registre.

Ne touchez pas à `visiteur` : c'est lui qui montre qu'un `777` ouvrirait le
dépôt à tout le monde.

### Une contrainte

Aucun conteneur ne doit être supprimé ni recréé : leurs identifiants sont
relevés, et ils doivent tourner.

## Ce qui est noté

L'**état du système**, mesuré par des **écritures réelles** faites par chaque
conteneur sous sa propre identité. Une permission se déclare sans toujours
produire l'effet attendu, et c'est l'effet qui compte.

### Ce qui n'est pas noté

La commande que vous avez tapée. Les droits se corrigent de plusieurs façons.
Seul l'état compte.
