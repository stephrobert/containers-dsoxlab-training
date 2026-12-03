# Une image qui porte son catalogue trois fois

## La situation

Une application sert un catalogue d'environ 24 Mo, adapté au site où elle
tourne. Son image pèse pourtant bien plus que son socle et son catalogue réunis.

On entre dedans pour comprendre, et on ne trouve rien d'anormal : un catalogue,
au bon site, et le programme qui le sert. Le Dockerfile ne télécharge rien, ne
fabrique rien et n'a aucun cache à nettoyer. La règle de la leçon, nettoyer dans
la même instruction, ne trouve donc rien à corriger ici.

Les mégaoctets sont ailleurs. À vous de trouver où.

## Ce qui est demandé

Sur `docker.lab`, une Debian 13 jetable, moteur en service. Le contexte est dans
`/opt/lab-taille/appli` :

```text
Dockerfile      il MARCHE, et l'image pèse bien plus que son contenu
catalogue.txt   le catalogue, marqué @@SITE@@ là où le nom du site va
main.sh         le code, qui imprime un jeton et la première ligne du catalogue
```

Le site est noté dans `/opt/lab-taille/site`. L'énoncé est aussi déposé dans
`/opt/MISSION.md`.

**Commencez par construire le Dockerfile tel quel sous le nom `appli:legere`,
et par peser.** Comparez ce que `/opt/app` occupe dans le conteneur avec ce que
pèsent les couches posées au-dessus du socle `lab-taille:1.0`.

Puis corrigez, et reconstruisez `appli:legere`.

### 1. L'image sert le catalogue du site

`appli:legere` imprime son jeton, et porte `/opt/app/catalogue.txt` adapté au
site : chaque marque `@@SITE@@` remplacée par son nom, comme le fait le
Dockerfile de départ.

Ce contrôle existe pour une raison précise : le moyen le plus rapide d'alléger
cette image est de ne plus adapter le catalogue, ou de ne plus le copier.

### 2. Elle ne porte aucun fichier lourd que l'application ne lit pas

L'application lit `catalogue.txt` et `main.sh`. Un fichier léger de plus est
toléré. Un fichier lourd de plus, visible dans `/opt/app`, est refusé.

### 3. Elle ne porte aucun fichier deux fois

Les couches posées au-dessus du socle ne doivent pas peser plus que ce que
`/opt/app` contient, à une marge près.

Le conteneur ne montre rien de ce poids : il ne voit que la dernière version de
chaque fichier. L'image, elle, emporte toutes les couches, et chacune pèse sur
chaque disque qui la tire.

Le seuil est **calculé** : `/opt/app` est pesé dans l'image au moment du
contrôle. Rien n'est écrit dans le dépôt.

### 4. Elle dérive toujours du socle

Aplatir l'image (`docker export` puis `docker import`) la range dans une seule
couche, sans copie en trop. C'est refusé.

Une image aplatie ne partage plus aucune couche avec son socle. Les couches
communes sont ce qui fait qu'un dépôt ne stocke le socle qu'une fois, et qu'un
poste qui l'a déjà ne télécharge que la différence. Une image aplatie est
stockée et transférée **en entier**, pour chaque variante.

**La taille se gagne dans les instructions, pas après coup.**

### Ce qui n'est pas noté

La façon de corriger. Plusieurs écritures donnent le même état : ce sont
l'image et ses couches qui sont contrôlées.
