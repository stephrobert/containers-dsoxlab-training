# Le job de CI de la stack relais ment

Sur `docker.lab`, le dépôt Git `/opt/lab-ci-relais/depot` porte une stack
Compose à deux services. `stock` sert une valeur, `front` la relaie en la
préfixant par `relais:`. Le service `verif`, du profil `tests`, interroge
`front` et compare sa réponse à `tests/attendu.txt`. `front` met quelques
secondes à démarrer : il charge son cache avant d'écouter.

Le script `ci.sh` du dépôt doit construire l'image du commit, démarrer la
stack, lancer le test et nettoyer. Aujourd'hui, il échoue sur un commit sain,
laisse ses conteneurs quand il échoue, se heurte à un autre job lancé en même
temps, et teste sans broncher un arbre modifié.

## Mission

Corrigez `ci.sh`, puis **commitez-le** : les contrôles jouent la version
commitée, dans des clones du dépôt.

- Sur un commit sain, le job rend `0`, et le test observe la valeur commitée
  dans `stock/valeur.txt`.
- Quand le test échoue, le job rend son code, `1`.
- Avec une modification non commitée, le job s'arrête avec le code `2` avant
  tout build, et nomme le fichier modifié.
- Deux jobs lancés en même temps sur le même commit réussissent tous les deux.
  Chaque nom de projet Compose commence par `relais-ci`.
- Après chaque job, en succès comme en échec, aucun conteneur, réseau ou volume
  d'un projet `relais-ci` ne reste sur le moteur.

Ne modifiez ni `compose.yaml`, ni les services, ni le test. Le `ci.sh` de
départ laisse des conteneurs `relais-ci` à chaque essai : retirez-les avant de
lancer `dsoxlab check`.

## Comment c'est vérifié

Les contrôles clonent votre dépôt et jouent `ci.sh` sur quatre cas : un commit
qui change la valeur servie, un commit qui casse la valeur attendue, une
modification non commitée, puis deux clones du même commit lancés ensemble.
Ils lisent les codes de retour et ce que le test a affiché, puis listent ce qui
reste sur le moteur. Les clones et leurs images sont retirés après les essais.
