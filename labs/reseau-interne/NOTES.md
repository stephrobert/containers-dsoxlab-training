# reseau-interne : deux isolations qui ne se ressemblent pas

## Ce que ce lab éprouve

Qu'il y a **deux** isolations, qu'on confond parce qu'on les appelle toutes les
deux « isoler » :

| Posture | Ce qu'elle donne | Pour quoi |
| --- | --- | --- |
| aucun réseau | ni interface, ni voisin, ni sortie | un traitement qui n'a besoin de personne |
| réseau interne | les membres se parlent par leur nom, et ne sortent pas | une base que seule son application doit joindre |

Le cours et la leçon obtiennent les deux postures en **créant** les conteneurs
avec la bonne option. Le challenge les reprenait tels quels jusqu'au
2026-12-02 (commande du site, lot 5). Il fait désormais transposer les mêmes
notions sur des conteneurs qui **tournent** et qu'on n'a pas le droit de
recréer : les gestes sont `docker network disconnect` et
`docker network connect`. Il ajoute une troisième posture, `guichet`, relié à
la fois au réseau interne et au réseau par défaut : le double rattachement que
la leçon présente comme un piège, voulu cette fois.

## Mesuré avant d'être écrit

Sur `docker.lab`, le 2026-10-30, pour le cours :

| Posture | interfaces hors loopback | joint le témoin | voisin par son nom |
| --- | --- | --- | --- |
| réseau par défaut | 1 | oui | non |
| aucun réseau | 0 | non | sans objet |
| réseau interne | 1 | non | oui |

Un conteneur d'un réseau interne n'a **aucune route par défaut**. L'isolation
n'est pas un filtrage posé devant lui, c'est l'absence du chemin.

Le 2026-12-02 (Docker 29.9.2), pour le challenge : `docker network disconnect
bridge` sur un conteneur du réseau par défaut ne lui laisse que `lo`. Un
conteneur relié à `bridge` et à un réseau interne joint le témoin **et** les
membres du réseau interne par leur nom.

## Les cinq conteneurs

| Conteneur | État attendu |
| --- | --- |
| `dehors` | le témoin, publié sur l'adresse routable : on n'y touche pas |
| `trieur` | plus aucune interface hors loopback, ne joint pas `dehors` |
| `stock` | sur `quarantaine` seul |
| `calcul` | sur `quarantaine` seul, joint `stock` par son nom |
| `guichet` | sur `bridge` et `quarantaine`, joint `stock` par son nom et `dehors` |

`quarantaine` est interne, en 172.29.19.0/24. Les identifiants des quatre
conteneurs à modifier sont relevés au setup dans
`/var/lib/dsoxlab/reseau-interne/identifiants` (root, 0600).

## Comment « sortir » est mesuré, et pourquoi pas contre Internet

Contre le témoin `dehors`, publié sur l'adresse routable de la machine.

Un lab qui dépendrait d'un accès sortant échouerait sur une machine isolée, et
son message parlerait d'isolation réussie alors qu'il n'y a pas de réseau du
tout : **il noterait l'inverse de ce qu'il mesure**. Le témoin local supprime
cette dépendance.

## Pourquoi les deux contrôles de `trieur` sont séparés

Le premier lit les interfaces **dans** le conteneur. Le second éprouve ce qu'il
**peut joindre**. Rattacher `trieur` à `quarantaine` le fait échouer au premier
et passer au second : la séparation permet au message de nommer la bonne cause.

## Pourquoi le témoin est protégé

Les contrôles « ne joint pas `dehors` » seraient vrais si `dehors`
disparaissait. Un préalable vérifie donc qu'il tourne **et** qu'il répond
depuis l'hôte. Le même préalable rend rouge le contrôle de `guichet`, qui doit
le joindre.

## L'état de départ est cassé, et c'est la règle du dépôt

Les quatre conteneurs à modifier sont sur le réseau par défaut et `quarantaine`
n'existe pas : les cinq contrôles sont faux. Avant de rendre la main, le setup
vérifie que `quarantaine` est absent et que `trieur` et `calcul` joignent le
témoin.

## Les fausses solutions et le contrôle qui les refuse

Jouées sur `docker.lab` le 2026-12-02, chacune sur un tirage neuf, le reste de
la solution étant juste :

| Fausse solution | Contrôles rouges | Note |
| --- | --- | --- |
| `trieur` recréé avec `--network none` | 1 et 2, par l'identifiant relevé | 60 |
| `trieur` rattaché à `quarantaine` au lieu d'être isolé | 1 | 80 |
| `quarantaine` créé sans `--internal` | 3 et 4 | 60 |
| `quarantaine` sur un autre sous-réseau | 3 | 80 |
| `stock` et `calcul` laissés aussi sur `bridge` | 4 | 80 |
| `guichet` retiré de `bridge` | 5 | 80 |
| témoin `dehors` arrêté | 2, 4 et 5 | 40 |

Ces triches sont à jouer à chaque réattestation, en plus du cycle 0, 100, 0.

## Un piège du cleanup, payé d'avance

Un réseau dont des conteneurs sont encore membres ne se supprime pas, et une
image dont des conteneurs dérivent non plus. Les conteneurs partent donc en
premier, le réseau et l'image ensuite, le socle en dernier. Une tâche finale
échoue si un conteneur ou un réseau du lab reste.

## Ce que le lab n'exige pas

Un ordre. Les conteneurs peuvent être rattachés puis détachés, ou l'inverse.
Seul l'état final compte, sur les conteneurs relevés au setup.
