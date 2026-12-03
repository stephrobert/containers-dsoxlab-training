# Une chaîne présentée, la racine pour confiance, un pull vérifié

## La situation

Le registre part en HTTP avec un produit déjà publié. Le setup tire une PKI à
trois niveaux : une racine, une intermédiaire qu'elle signe, et le certificat
du registre signé par l'intermédiaire. Les clés des deux autorités sont
retirées à la fin du setup : l'apprenant sert et fait confiance, il ne signe
rien. Aucune identité privée n'est versionnée.

Le geste est celui de la leçon (`http.tls` dans le `config.yml` monté sur
`/etc/distribution/config.yml`, `ca.crt` dans
`/etc/docker/certs.d/<hôte:port>/`). La situation est autre : la leçon signe le
certificat directement par son autorité, ici il faut présenter la chaîne.

Le nom pointe sur l'adresse réseau de la VM : la boucle locale est non
sécurisée **par défaut** dans Docker et ne pourrait pas prouver ce lab.

## Les quatre contrôles

1. Un client qui ne connaît que la racine vérifie le registre (`curl --cacert
   racine.crt`), et `/v2/` ne répond plus 200 en HTTP. curl ne va pas chercher
   l'intermédiaire ailleurs : il ne réussit que si le registre la présente.
2. Docker tire le produit, et son identité est celle relevée au setup. Le
   setup retire la copie locale du produit après le push : un registre recréé
   sur un stockage vide ne peut donc pas être rempli de nouveau.
3. Un fichier `.crt` du répertoire de confiance est la racine.
4. Sans le répertoire de confiance, le pull échoue avec une erreur X.509.
   Cette mesure détecte une exception `insecure-registries` par nom ou par
   plage d'adresses, et un nom résolu vers la boucle locale. Le contrôle
   refuse aussi une entrée `IndexConfigs` marquée non sécurisée ; une entrée
   absente ne suffit pas à conclure, les registres sécurisés ordinaires n'y
   figurant pas forcément.

Les contrôles 2 à 4 exigent d'abord que le registre réponde en HTTPS, vérifié
avec la racine et l'intermédiaire réunies (`ensemble.pem`, privé du banc). Ils
ne récompensent donc pas l'état initial, et une chaîne manquante n'efface pas
le reste du travail.

## Les fausses solutions jouées

Le 2026-12-03 sur `docker.lab`, Docker 29.9.2, chacune refusée par le contrôle
qui nomme sa cause :

| Fausse solution | Note | Refusée par |
| --- | --- | --- |
| certificat seul présenté, intermédiaire dans certs.d | 2/4 | contrôles 1 et 3 |
| chaîne présentée, intermédiaire dans certs.d | 3/4 | contrôle 3 |
| certificat seul présenté, racine dans certs.d | 2/4 | contrôles 1 et 2 |
| chaîne et racine, registre recréé sur un stockage vide | 3/4 | contrôle 2 |

Le troisième cas montre que Docker, comme curl, ne va pas chercher
l'intermédiaire : avec la racine seule, le pull échoue.

## Le nettoyage

Il retire le registre, les images étiquetées du lab, la résolution de nom, le
répertoire de confiance et le répertoire privé de la PKI, sans redémarrer le
démon Docker. `registry:3.1.2` et `alpine:3.24.3` ne sont retirées que si ce
lab les a tirées (marqueurs dans `/var/tmp`).
