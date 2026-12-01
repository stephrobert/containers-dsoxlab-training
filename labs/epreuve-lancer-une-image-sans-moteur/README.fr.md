# epreuve-lancer-une-image-sans-moteur : l'épreuve du niveau 1

## Ce que cette épreuve éprouve

Faire tourner une image publiée sans aucun moteur de conteneurs, avec les seuls
outils de bas niveau : skopeo pour la copier, umoci pour en tirer un bundle,
runc pour le lancer. Elle clôt la section « Exécuter un conteneur » et ne
réexplique rien. Les leçons qui la préparent sont `lire-image-oci`,
`runtime-oci`, `limiter-un-conteneur` et `conteneur-a-la-main`.

Son `lab_type: challenge` autorise son `exam_passing_score`, fixé à **75**. Les
cinq contrôles sont de poids égal : quatre sur cinq donnent 80, trois sur cinq
donnent 60 et échouent.

## Pourquoi le digest attendu est relevé au run

La référence `docker.io/library/busybox:1.37.0` désigne un **index**
multi-plateforme, et l'épreuve demande la variante `linux/amd64` copiée **par
son digest**. Écrire ce digest en dur dans le test le figerait : le jour où
l'éditeur republie le tag, le lab refuserait du travail juste.

Le `setup.yaml` lit donc l'index au moment du `run` et consigne le digest de
l'entrée `linux/amd64` dans `/root/.epreuve-sans-moteur.json`. Le contrôle
compare à cette valeur. Mesuré le 2026-12-01 avec skopeo 1.18.0 : la copie
vers un layout OCI garde ce digest tel quel, sans option.

Le contrôle ne peut pas distinguer une copie par le tag d'une copie par le
digest : le même jour, les deux produisent le même layout. Il vérifie donc ce
qui se mesure, le manifeste porté sous le tag et sa trace dans `digest.txt`.
Copier par le digest de l'index, comme dans la leçon `lire-image-oci`, est
accepté : avec la plateforme imposée, le layout porte le même manifeste.
`digest.txt` attend celui du manifeste `linux/amd64`, et l'énoncé le dit, car
l'apprenant qui reproduit la leçon a sous la main le digest de l'index.

## Pourquoi le reçu doit couvrir chaque blob

Un reçu `sha256sum` qui passe ne prouve rien s'il ne liste qu'une partie des
fichiers. Le contrôle fait donc deux choses : il vérifie que l'ensemble des
chemins du reçu couvre tous les fichiers de `image/blobs/`, puis il joue
`sha256sum -c` depuis `image/`. Les chemins doivent être relatifs à `image/`,
sinon le reçu ne se vérifie plus après un déplacement du layout.

## Pourquoi le plafond se lit dans le cgroup

Écrire `memory.limit` dans `config.json` ne prouve pas que le noyau l'applique.
Le contrôle part du PID que rapporte `runc state`, lit son cgroup dans
`/proc/<pid>/cgroup`, puis la valeur de `memory.max` à cet endroit. Il ne
suppose aucun chemin : mesuré le 2026-12-01 avec runc 1.1.15, le cgroup est
créé sous la tranche de l'utilisateur qui a lancé `sudo`, pas sous
`system.slice`.

## Versions mesurées

Debian 13, runc 1.1.15, umoci 0.4.7, skopeo 1.18.0 et jq 1.7.1, épinglés par
le `setup.yaml`.

## Ce que l'épreuve ne mesure pas

Le réseau du conteneur, les montages, l'utilisateur non root et les profils
seccomp. Elle ne demande pas non plus de vérifier une signature : ce sujet
vient plus tard dans le parcours.
