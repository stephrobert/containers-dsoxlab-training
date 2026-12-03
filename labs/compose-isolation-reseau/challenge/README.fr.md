# Un guichet consulte deux services qui s'ignorent

Trois images locales sont prêtes sur `docker.lab`, mais aucun conteneur ne tourne :

- `dsoxlab-compose-net:guichet` relaie `/cgi-bin/stock` vers
  `http://stock:8080/value.txt` et `/cgi-bin/tarifs` vers
  `http://tarifs:8080/value.txt` ;
- `dsoxlab-compose-net:stock` sert `/value.txt` sur le port `8080` ;
- `dsoxlab-compose-net:tarifs` sert `/value.txt` sur le port `8080`.

`stock` et `tarifs` appartiennent à deux équipes différentes. Le guichet doit
pouvoir consulter les deux, mais une faille dans l'un ne doit pas donner accès à
l'autre.

## Mission

Écrivez `/opt/lab-compose-net/compose.yaml`, projet `dsoxlab-isolation-reseau`.
Déclarez exactement trois services nommés `guichet`, `stock` et `tarifs` avec
leurs images et commandes fournies, sans montages, mode privilégié ni capacités
supplémentaires.

- `stock` et `tarifs` ne doivent pas pouvoir se joindre, ni par leur nom ni par
  l'adresse IP de l'autre.
- Ni `stock` ni `tarifs` ne doit avoir de sortie hors de la machine.
- Le guichet joint les deux.
- Publiez seulement le port `8080` de `guichet`, sur `127.0.0.1:18088`.
  `http://127.0.0.1:18088/cgi-bin/stock` et
  `http://127.0.0.1:18088/cgi-bin/tarifs` doivent rendre les valeurs actuelles.

Utilisez des réseaux bridge gérés par Compose. Ne raccordez aucun service à un
réseau dont il n'a pas besoin. Gardez la découverte par nom : ne fixez pas
d'adresses IP et ne touchez pas au pare-feu de Docker. La déclaration doit
recréer tous les services sans construction, téléchargement ni étape manuelle.

Les contrôles changent temporairement les deux valeurs, puis les restaurent. Ils
rejouent l'essai d'isolement après une recréation forcée des trois services.

L'énoncé est aussi déposé dans `/opt/MISSION.md`.
