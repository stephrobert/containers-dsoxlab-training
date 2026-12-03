# images-optimiser-la-taille : ce qu'une couche garde

## Ce que ce lab éprouve

Qu'une image peut porter plusieurs fois le même fichier sans que le conteneur
le montre. Le challenge pose deux causes, et aucune n'est celle que la leçon
corrige (un nettoyage joué une instruction trop tard) :

- un `RUN sed -i` adapte le catalogue au site APRÈS sa copie : la couche du
  `RUN` enregistre le fichier entier une seconde fois, pour une ligne changée ;
- `COPY .` emporte `catalogue.txt.orig`, une copie laissée dans le contexte.

Le conteneur est juste : un catalogue visible, au bon site. Le défaut ne se
voit qu'à la pesée des couches. Le cours fait pratiquer `chown` après copie,
contexte trop large et lien physique : l'apprenant a les gestes, il doit
reconnaître le mécanisme dans une instruction qu'aucun exercice ne montre.

## Mesuré avant d'être écrit

Sur `docker.lab`, le 2026-12-03, Docker 29.9.2, magasin containerd. Le
catalogue pèse 24,3 Mo (18 Mo tirés au hasard, encodés en base64).

| Forme | Couches ajoutées (`docker history`) | `/opt/app` (`du`) | `DISK USAGE` |
| --- | --- | --- | --- |
| Dockerfile de départ | 48,7 Mo (`COPY .`) + 24,3 Mo (`RUN sed`) | 47,5 Mo | 141 Mo |
| contexte corrigé avant le build | 24,3 Mo (`COPY .`) | 23,8 Mo | 55,7 Mo |
| étapes, mais `COPY .` gardé | 48,7 Mo | 47,5 Mo | 98,4 Mo |
| aplatie | une couche de 33,4 Mo | 23,8 Mo | 55,7 Mo |

Le socle `lab-taille:1.0` pèse 13 Mo en `DISK USAGE` : alpine (9,08 Mo) et une
couche de 12,3 kB.

## Les quatre contrôles

1. L'image imprime son jeton, et le catalogue a l'empreinte relevée par le
   setup après adaptation au site. L'empreinte est calculée par le contrôle,
   dans l'image.
2. Aucun fichier de plus de 100 kB que l'application ne lit pas dans
   `/opt/app`. Un Dockerfile ou un `.dockerignore` copiés par `COPY .` sont
   tolérés : ils ne pèsent rien.
3. Les couches ajoutées au socle pèsent au plus 1,3 fois ce que `/opt/app`
   contient. La bonne écriture est à 1,0, le fichier porté deux fois à 1,5
   (73 Mo pour 47,5) ou 2,0 (48,7 Mo pour 24,3 sans la copie de sauvegarde).
   La référence est ce que l'image contient : une copie visible est le
   travail du contrôle 2, celui-ci ne voit que ce qui est porté sans être
   visible.
4. Les couches du socle sont le préfixe de celles de l'image : une image
   aplatie est refusée.

Aucun seuil absolu n'est écrit : le contrôle 3 pèse `/opt/app` dans l'image au
moment de la notation.

## Les fausses solutions jouées

Le 2026-12-03, sur `docker.lab`, chacune refusée par le contrôle qui nomme sa
cause :

| Fausse solution | Note | Refusée par |
| --- | --- | --- |
| Dockerfile de départ | 2/4 | contrôles 2 et 3 |
| `.dockerignore` seul, `RUN sed` gardé | 3/4 | contrôle 3 |
| étapes de construction, `COPY .` gardé | 3/4 | contrôle 2 |
| bonne image aplatie | 3/4 | contrôle 4 |
| catalogue copié sans adaptation | 3/4 | contrôle 1 |

Une correction faite dans le contexte (catalogue adapté, copie retirée, puis
`COPY .`) est acceptée : 4/4, une seule couche de 24,3 Mo.

## L'état de départ est cassé, et c'est la règle du dépôt

Le setup **ne construit pas** l'image : les quatre contrôles sont faux avant
tout travail. Une tâche vérifie que le socle existe, que l'image de l'apprenant
n'existe pas, que le Dockerfile porte son `RUN sed -i` et que la copie de
sauvegarde est là.

## Le nettoyage

Le cache du constructeur part avec le reste : ce lab pèse des couches, et un
cache survivant servirait une couche fabriquée au passage précédent. alpine
n'est retirée que si ce lab l'a tirée, après les images qui en dérivent.
