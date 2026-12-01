# Lancer une image sans moteur

Sur `oci.lab`, aucun moteur de conteneurs n'est installé. Vous disposez de
`skopeo`, `umoci`, `runc` et `jq`. La référence à lancer est
`docker.io/library/busybox:1.37.0`, pour la plateforme `linux/amd64`.

Tout se passe dans `/srv/epreuve`, en root (`sudo -i`).

## Ce qui est attendu à la fin

1. `image/` est un layout OCI qui porte la variante `linux/amd64` de la
   référence, **copiée par digest**, sous le tag `livraison`. `digest.txt`
   consigne, sur une ligne et sous la forme `sha256:...`, le digest que le
   layout porte sous ce tag : celui du **manifeste `linux/amd64`**, pas celui de
   l'index.
2. `blobs.sha256` est un reçu au format de `sha256sum` qui couvre **chaque
   blob** de `image/`, avec des chemins relatifs à `image/`. Depuis `image/`,
   `sha256sum -c ../blobs.sha256` passe.
3. `bundle/` est un bundle OCI fabriqué depuis cette image.
4. Un conteneur runc nommé `escale` tourne en arrière-plan depuis `bundle/`,
   et son nom de machine est `quai-nord`.
5. Sa mémoire est plafonnée à **64 Mio**, et ce plafond se lit dans son cgroup.

## Comment vous êtes noté

Cinq contrôles de poids égal, et **seul l'état final compte** : deux façons
d'obtenir le même état reçoivent la même note. Le seuil est de **75 sur 100**.

Les indices coûtent des points : `dsoxlab hint`.
