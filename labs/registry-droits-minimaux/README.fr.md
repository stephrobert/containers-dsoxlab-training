# Donner à chaque compte le droit utile

Un mot de passe dit **qui** vous êtes. Les **droits** disent ce que vous pouvez faire. Ici un service à part les décide et remet un **jeton** au registre.

Page associée : [Servir un registre de confiance, et s'y authentifier](https://www.stephane-robert.info/docs/conteneurs/registres/distribution/).

## 🔧 Avant de commencer

```bash
dsoxlab run registry-droits-minimaux
```

Le lab prépare ses fichiers dans `/opt/lab-registry-rights`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔑 1. Emprunter les clés du lab

```bash
mkdir essai-droits
cd essai-droits
```

Tout se passe dans un dossier d'essai.

```bash
mkdir cles
sudo cp /opt/lab-registry-rights/certs/server.crt /opt/lab-registry-rights/certs/server.key /opt/lab-registry-rights/certs/jwks.json cles/
sudo chown -R $USER cles
```

Le service de droits signe les jetons avec une clé, le registre les vérifie. On recopie celles du lab, sans les modifier.

## 📜 2. Écrire les droits

`users` liste les comptes (mots de passe `secret-lea` et `secret-noe`, chiffrés). `acl` dit, pour un compte et un dépôt, les actions permises : `pull` télécharger, `push` publier.

```bash
nano auth.yml
```

```yaml
server:
  addr: ":5001"
token:
  issuer: essai
  expiration: 60
  certificate: /cles/server.crt
  key: /cles/server.key
users:
  lea:
    password: "$2y$05$trH5sGTInNoMHNo36N4mfeShGtSG6Pb8Oj36629ILXL2jHjGlXN1G"
  noe:
    password: "$2y$05$ynm/WoMgljSqzfMZQ.22w.k6DC4OIBzARXbQvwiKUWWG3rf/bdGW6"
acl:
  - match: {account: lea, name: atelier/outil}
    actions: [pull, push]
  - match: {account: noe, name: atelier/outil}
    actions: [pull]
```

## 🚀 3. Lancer les deux services

```bash
docker run -d --name essai-droits-auth -p 127.0.0.1:15548:5001 \
  -v ~/essai-droits:/conf:ro -v ~/essai-droits/cles:/cles:ro \
  cesanta/docker_auth@sha256:13c3c325f51fe1b7650356fb3613fd833242d73e249e024d00396b1f16496464 /conf/auth.yml
```

```bash
docker run -d --name essai-droits-registre -p 127.0.0.1:15547:5000 -v ~/essai-droits/cles:/cles:ro \
  -e REGISTRY_AUTH=token -e REGISTRY_AUTH_TOKEN_REALM=http://127.0.0.1:15548/auth \
  -e REGISTRY_AUTH_TOKEN_SERVICE=essai -e REGISTRY_AUTH_TOKEN_ISSUER=essai \
  -e REGISTRY_AUTH_TOKEN_ROOTCERTBUNDLE=/cles/server.crt -e REGISTRY_AUTH_TOKEN_JWKS=/cles/jwks.json \
  registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 3
```

## ✍️ 4. L'éditrice publie

```bash
echo secret-lea | docker --config ~/essai-droits/lea login -u lea --password-stdin 127.0.0.1:15547
docker tag alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a 127.0.0.1:15547/atelier/outil:1
docker --config ~/essai-droits/lea push -q 127.0.0.1:15547/atelier/outil:1
```

```text

WARNING! Your credentials are stored unencrypted in '/home/ansible/essai-droits/lea/config.json'.
Configure a credential helper to remove this warning. See
https://docs.docker.com/go/credential-store/

Login Succeeded
127.0.0.1:15547/atelier/outil:1

 Info -> Not all multiplatform-content is present and only the available single-platform image was pushed
         sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a -> sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d
```

Chaque compte a son dossier de connexion, pour ne pas les mélanger.

## 📥 5. Le lecteur télécharge, mais ne publie pas

```bash
echo secret-noe | docker --config ~/essai-droits/noe login -u noe --password-stdin 127.0.0.1:15547
docker --config ~/essai-droits/noe pull -q 127.0.0.1:15547/atelier/outil:1
```

```text

WARNING! Your credentials are stored unencrypted in '/home/ansible/essai-droits/noe/config.json'.
Configure a credential helper to remove this warning. See
https://docs.docker.com/go/credential-store/

Login Succeeded
127.0.0.1:15547/atelier/outil:1
```

```bash
docker tag alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a 127.0.0.1:15547/atelier/outil:2
docker --config ~/essai-droits/noe push 127.0.0.1:15547/atelier/outil:2
```

```text
failed commit on ref "manifest-sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d": server message: insufficient_scope: authorization failed
```

`insufficient_scope` : le compte est reconnu, le droit manque.

## ✂️ 6. Retirer un droit

Videz la liste de `noe`.

```bash
nano auth.yml
```

```yaml
server:
  addr: ":5001"
token:
  issuer: essai
  expiration: 60
  certificate: /cles/server.crt
  key: /cles/server.key
users:
  lea:
    password: "$2y$05$trH5sGTInNoMHNo36N4mfeShGtSG6Pb8Oj36629ILXL2jHjGlXN1G"
  noe:
    password: "$2y$05$ynm/WoMgljSqzfMZQ.22w.k6DC4OIBzARXbQvwiKUWWG3rf/bdGW6"
acl:
  - match: {account: lea, name: atelier/outil}
    actions: [pull, push]
  - match: {account: noe, name: atelier/outil}
    actions: []
```

```bash
docker restart essai-droits-auth
sleep 3
docker --config ~/essai-droits/noe pull 127.0.0.1:15547/atelier/outil:1
```

```text
Error response from daemon: pull access denied for 127.0.0.1:15547/atelier/outil, repository does not exist or may require 'docker login'
```

Le service ne relit son fichier qu'au redémarrage. Un jeton déjà remis reste valable jusqu'à son expiration.

## 🧹 Nettoyage

```bash
docker rm -f essai-droits-auth essai-droits-registre
docker rmi 127.0.0.1:15547/atelier/outil:1 127.0.0.1:15547/atelier/outil:2
cd
rm -rf essai-droits
```

Les deux services, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : deux comptes valides, et aucun ne peut distribuer l'image.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge registry-droits-minimaux
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run registry-droits-minimaux
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check registry-droits-minimaux
```
