# Le disque se remplit, et aucun volume n'est en cause

## La situation

Le serveur alerte : la partition qui porte `/var` se remplit. Trois conteneurs
tournent, aucun n'a de volume, et l'image qu'ils partagent pèse quelques
mégaoctets. Pourtant le disque perd de la place.

Ce qui le remplit, c'est la couche d'écriture d'un des conteneurs. Il faut
trouver lequel, voir ce qu'il a écrit, noter combien cela pèse, puis rendre la
place. Le conteneur porte un état qu'on ne veut pas perdre : **pas question de
le supprimer ni de le recréer**.

## Ce qui est demandé

Sur `docker.lab`, une Debian 13 jetable, moteur en service. Trois conteneurs
**tournent déjà** : `collecteur`, `indexeur` et `archiveur`. Le setup a tiré au
sort lequel remplit le disque, le fichier en cause et sa taille : rien ne se
recopie d'un passage à l'autre.

Les trois réponses vont dans `/opt/lab-stockage/reponses.txt`, une ligne par
entrée, sans espace autour du signe égal. L'énoncé est aussi déposé dans
`/opt/MISSION.md`.

### 1. Le coupable

À la ligne `coupable=`, le conteneur dont la couche d'écriture pèse le plus.

**Méfiez-vous des tailles apparentes.** Un fichier peut annoncer une grande
taille sans occuper de blocs sur le disque. Pesez les couches.

### 2. Le fichier en cause

À la ligne `fichier=`, le chemin absolu du fichier qui remplit la couche, **vu
depuis le conteneur**.

### 3. Le poids de la couche, relevé avant d'agir

À la ligne `taille=`, ce que pesait la couche d'écriture du coupable, en Mio
(1 Mio vaut 1 048 576 octets), arrondi à l'entier. Une unité d'écart est
acceptée.

Relevez-le **avant** de rendre la place : après, il ne dit plus rien.

### 4. La place est rendue, sans recréer aucun conteneur

La couche d'écriture du coupable doit redescendre sous 1 Mio. Les trois
conteneurs doivent être ceux que le setup a lancés, et tourner : leurs
identifiants sont relevés.

### Un conseil d'outillage

Pour regarder sous la racine du moteur, sur l'hôte, il faut être root. Les
commandes `docker` suffisent pour tout le reste.

## Ce qui est noté

L'**état du système** et les trois réponses, comparées à ce que le setup a tiré
au sort.

### Ce qui n'est pas noté

La commande que vous avez tapée. Le coupable, le fichier et le poids se trouvent
de plusieurs façons. Seuls le résultat et l'état comptent.
