# Quel composant est saturé ?

Une API de devis est faite de deux composants fournis : une passerelle et un
calculateur, qui consomme du CPU. Aujourd'hui, ses traces ne permettent pas de
suivre une requête d'un composant à l'autre, et ses journaux exposent des
en-têtes sensibles. Réglez la stack dans
`/opt/dsoxlab-compose-correlation-et-saturation`, sans réécrire les
applications.

## Les réglages fournis

Chaque composant lit trois variables d'environnement :

- `ROLE` vaut `gateway` (la passerelle) ou `worker` (le calculateur) ;
- `CORRELATE` vaut `"1"` pour reprendre l'en-tête `X-Request-ID` reçu, `"0"`
  sinon ;
- `SAFE_LOGS` vaut `"1"` pour ne journaliser que les champs sûrs, `"0"` pour
  journaliser aussi tous les en-têtes reçus.

`/quote?quantity=N` rend un devis. Le calculateur consomme 0,12 seconde de CPU
par devis.

## Ce qui est demandé

1. Réglez la stack fournie, projet
   `dsoxlab-compose-correlation-et-saturation-stack`, dans
   `/opt/dsoxlab-compose-correlation-et-saturation`. Aucun code à écrire.
2. Chaque requête porte un en-tête `X-Request-ID`. La même valeur doit se
   retrouver dans la trace JSON de la passerelle, dans celle du calculateur et
   dans la réponse. Une quantité de 1 à 20 rend `quantity` et `total_cents`, à
   125 centimes par article. Une quantité invalide rend HTTP 400.
3. Posez des quotas CPU durs : un CPU pour la passerelle, un quart de CPU pour
   le calculateur.
4. Avec ces réglages, la saturation doit se voir sur le calculateur. Le contrôle
   envoie lui-même 16 requêtes, quatre à la fois, et lit `cpu.stat` dans le
   cgroup de chaque conteneur. Le calculateur doit avoir été réellement bridé,
   avoir consommé au moins 100 000 microsecondes de CPU par requête, et plus du
   double de la passerelle. Vous n'avez rien à mesurer ni à rendre : ce sont vos
   quotas qui produisent ce résultat.
5. Aucun journal ne contient l'en-tête `Authorization`. Le contrôle place aussi
   dans ses requêtes une valeur secrète inventée pour l'occasion : elle ne doit
   apparaître dans aucun journal. Les journaux ne gardent que le composant,
   l'événement, le `request_id`, la quantité et le total.
6. Gardez l'image fournie, les labels et des namespaces cgroup privés, sans
   capacité ajoutée ni conteneur privilégié. Recréez la stack depuis votre
   déclaration Compose : un réglage fait à la main ne survit pas à la
   recréation.

## Comment c'est vérifié

Les contrôles relisent l'état de la stack et lancent la charge eux-mêmes.

Le contrôle des journaux vérifie aussi qu'il sait refuser. Il lance à part une
copie de votre stack, avec vos quotas et votre corrélation, mais avec
`SAFE_LOGS: "0"` sur le calculateur. Cette copie doit être refusée. Le contrôle
la retire ensuite, sans afficher de journal brut ni de secret.
