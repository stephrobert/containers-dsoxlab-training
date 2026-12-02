# Isoler sans recréer

## La situation

Cinq conteneurs tournent en production sur `docker.lab`. Ils portent un état
qu'on ne veut pas perdre : **aucun ne doit être recréé**. Trois demandes
arrivent quand même.

La sécurité veut que `trieur`, qui traite des fichiers déposés par des clients,
ne joigne plus rien. L'équipe applicative veut que `stock` ne soit joignable que
par `calcul`, et que ni l'un ni l'autre ne sorte. Et `guichet`, le point
d'entrée des clients, doit lire `stock` tout en gardant son accès à l'extérieur.

La leçon recrée ses conteneurs avec la bonne option dès le départ. Ici, ce
n'est pas permis : tout se fait sur les conteneurs qui tournent.

## Ce qui est demandé

Sur `docker.lab`, une Debian 13 jetable, moteur en service. Les cinq conteneurs
sont bâtis sur `lab-isolation:1.0`, qui écoute sur son port 80 et répond un
jeton. Tous sont sur le réseau par défaut, donc tous sortent, et aucun ne
résout le nom d'un autre.

```text
dehors    LE TÉMOIN, publié sur l'adresse routable. N'Y TOUCHEZ PAS.
trieur    ne doit plus avoir AUCUN réseau
stock     doit être CONFINÉ avec calcul
calcul    doit joindre stock PAR SON NOM, sans sortir
guichet   doit joindre stock PAR SON NOM, et sortir ENCORE
```

L'énoncé et l'adresse routable de la machine sont dans `/opt/MISSION.md`.

### 1. `trieur` n'a plus aucune interface réseau

Hors loopback, il ne doit rien rester. Le contrôle regarde les interfaces
**dans** le conteneur.

### 2. `trieur` ne joint pas `dehors`

C'est la conséquence, et elle se mesure à part : le premier contrôle lit la
configuration, celui-ci éprouve ce que le conteneur peut faire.

### 3. Un réseau `quarantaine`, interne, en 172.29.19.0/24

Interne : ses membres n'ont aucune route par défaut. Le sous-réseau est imposé.

### 4. `stock` et `calcul` se parlent sans sortir

- les deux sont sur `quarantaine` ;
- `calcul` joint `stock` **par son nom** ;
- ni l'un ni l'autre ne joint `dehors`.

### 5. `guichet` joint `stock` et sort encore

- `guichet` joint `stock` **par son nom** ;
- `guichet` joint toujours `dehors`.

### Ce qu'il faut savoir avant de commencer

**Chaque contrôle compare l'identifiant du conteneur à celui que le setup a
relevé.** Un conteneur supprimé puis relancé, même sous le même nom, est refusé.

Le réseau d'un conteneur qui tourne se modifie avec `docker network connect` et
`docker network disconnect`. Un conteneur peut appartenir à plusieurs réseaux à
la fois. Il garde une interface, et une route, par réseau.

### Ne touchez pas à `dehors`

C'est le témoin de ce qui est hors du réseau. Les contrôles vérifient qu'il
tourne et qu'il répond depuis l'hôte : sans lui, « ne joint pas `dehors` » ne
prouverait rien.

### Un conseil d'outillage

Lisez la réponse, pas seulement le code de retour : `docker exec <nom> nc -w 3
<cible> 80` doit afficher un jeton. Pour comprendre une sortie qui persiste,
regardez la table de routage du conteneur : `docker exec <nom> ip route`.

## Ce qui est noté

L'**état du système**, sur les conteneurs relevés au setup : leurs interfaces,
leurs réseaux, ce qu'ils joignent et ce qu'ils ne joignent pas.

### Ce qui n'est pas noté

Les commandes que vous avez tapées, et leur ordre.
