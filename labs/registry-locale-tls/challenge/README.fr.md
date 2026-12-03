# Un registre signé par une autorité intermédiaire

Sur `docker.lab`, `dsoxlab-tls-registry` sert déjà un produit dans son
stockage, mais seulement en HTTP. Le nom `registry-tls.lab.test` désigne
**l'adresse réseau de la VM**, port `15443`, pas la boucle locale. Docker refuse
donc le registre tant que TLS et sa confiance ne sont pas configurés.

Le service achats a fait signer le certificat du registre par sa PKI : une
**racine**, qui signe une autorité **intermédiaire**, qui signe le certificat
du registre. Les postes de l'entreprise ne connaissent que la racine.

L'atelier `/opt/lab-registry-tls` contient :

- `config.yml`, monté dans `/etc/distribution/config.yml` du conteneur ;
- `certs/`, monté dans `/certs` du conteneur :
  - `server.crt` et `server.key`, le certificat du registre et sa clé ;
  - `intermediaire.crt`, l'autorité qui a signé `server.crt` ;
  - `racine.crt`, l'autorité qui a signé `intermediaire.crt` ;
- `data/`, le stockage existant, à conserver.

## Mission

- Servez le registre en TLS et redémarrez-le.
- Un client qui ne connaît que la racine doit pouvoir le vérifier.
- Faites confiance à la **racine** dans le répertoire de confiance Docker
  propre à `registry-tls.lab.test:15443`.
- Faites réussir `docker pull registry-tls.lab.test:15443/catalogue/appli:1.0`.
  Le produit n'existe plus que dans le stockage du registre.
- Le certificat doit être vérifié : ni exception `insecure-registries`, ni
  `curl -k`, ni nom résolu vers la boucle locale.

Pour vérifier le registre comme le ferait un poste de l'entreprise :

```bash
curl --noproxy '*' --cacert /opt/lab-registry-tls/certs/racine.crt \
  https://registry-tls.lab.test:15443/v2/
```

Ne modifiez pas les certificats fournis, ne signez rien vous-même. Le lab ne
contacte aucun registre public pour les contrôles.

L'énoncé est aussi déposé dans `/opt/MISSION.md`.
