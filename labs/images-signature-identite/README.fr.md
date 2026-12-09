# Vérifier qui a signé une archive

Une somme de contrôle détecte un fichier changé, mais n'identifie personne. Une **signature** prouve qu'une clé précise a signé ces octets, et un **certificat** relie cette clé à une identité.

Page associée : [Vérifier ce que contient une image, et qui l'a signée](https://www.stephane-robert.info/docs/conteneurisation/supply-chain-images/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-signature-identite
```

Le lab prépare un service dans `/opt/lab-image-signature`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔢 1. Une somme ne suffit pas

```bash
mkdir essai-signature
cd essai-signature
```

Tout se passe dans un dossier d'essai.

```bash
echo livraison > colis.txt
sha256sum colis.txt > colis.sha256
echo piege > colis.txt
sha256sum colis.txt > colis.sha256
sha256sum -c colis.sha256
```

```text
colis.txt: OK
```

Quelqu'un a changé le colis **et** republié la somme : le contrôle dit `OK`. La somme prouve que le fichier n'a pas changé depuis qu'on l'a calculée, pas qui l'a calculée.

## ✍️ 2. Signer et vérifier

```bash
echo livraison > colis.txt
openssl genrsa -out equipe.key 2048
openssl pkey -in equipe.key -pubout -out equipe.pub
openssl dgst -sha256 -sign equipe.key -out colis.sig colis.txt
openssl dgst -sha256 -verify equipe.pub -signature colis.sig colis.txt
```

```text
Verified OK
```

`equipe.key` est la clé privée : elle reste secrète. `equipe.pub` est la clé publique : on la partage. On signe avec la privée, on vérifie avec la publique.

## 🩹 3. Un octet change

```bash
echo autre > colis.txt
openssl dgst -sha256 -verify equipe.pub -signature colis.sig colis.txt
echo "code : $?"
```

```text
Verification failure
code : 1
```

`Verification failure`, code `1`. La signature ne vaut que pour les octets exacts qu'on a signés.

```bash
echo livraison > colis.txt
```

## 🎭 4. Une autre clé signe

```bash
openssl genrsa -out intrus.key 2048
openssl dgst -sha256 -sign intrus.key -out intrus.sig colis.txt
openssl dgst -sha256 -verify equipe.pub -signature intrus.sig colis.txt
echo "code : $?"
```

```text
Verification failure
code : 1
```

La signature est bien formée, mais elle ne vient pas de la clé de l'équipe : refus.

## 🏛️ 5. Une autorité atteste l'identité

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 30 -subj /CN=essai-ca 2> /dev/null
```

La **CA** (autorité de certification) est celle en qui on a confiance. Son certificat `ca.crt` est la racine.

```bash
openssl req -new -key equipe.key -subj /CN=equipe -out equipe.csr
echo 'subjectAltName=URI:spiffe://essai/equipe' > equipe.ext
openssl x509 -req -in equipe.csr -CA ca.crt -CAkey ca.key -days 10 -extfile equipe.ext -out equipe.crt 2>&1 | tail -1
```

```text
subject=CN=equipe
```

La CA signe la clé de l'équipe et y colle l'identité `spiffe://essai/equipe`.

```bash
openssl verify -CAfile ca.crt equipe.crt
openssl x509 -in equipe.crt -noout -ext subjectAltName
```

```text
equipe.crt: OK
X509v3 Subject Alternative Name:
    URI:spiffe://essai/equipe
```

`OK` : le certificat remonte bien à la CA. Puis on lit l'identité qu'il porte.

## 🪪 6. Un certificat que personne n'a signé

```bash
openssl req -x509 -key intrus.key -subj /CN=equipe -addext subjectAltName=URI:spiffe://essai/equipe -days 10 -out faux.crt
openssl verify -CAfile ca.crt faux.crt
echo "code : $?"
```

```text
error 18 at 0 depth lookup: self-signed certificate
error faux.crt: verification failed
code : 2
```

Le faux certificat affiche la même identité, mais il s'est signé lui-même : il ne remonte pas à la CA, donc refus.

## 👤 7. Valide, mais pas la bonne identité

```bash
openssl req -new -key intrus.key -subj /CN=stagiaire -out stagiaire.csr
echo 'subjectAltName=URI:spiffe://essai/stagiaire' > stagiaire.ext
openssl x509 -req -in stagiaire.csr -CA ca.crt -CAkey ca.key -days 10 -extfile stagiaire.ext -out stagiaire.crt 2> /dev/null
openssl verify -CAfile ca.crt stagiaire.crt
openssl x509 -in stagiaire.crt -noout -ext subjectAltName
```

```text
stagiaire.crt: OK
X509v3 Subject Alternative Name:
    URI:spiffe://essai/stagiaire
```

Ce certificat est valide pour la CA, mais l'identité est `stagiaire`. La chaîne ne suffit pas : il faut aussi comparer l'identité, mot pour mot, avec celle qu'on approuve.

## ⌛ 8. Un certificat périmé

```bash
openssl x509 -req -in equipe.csr -CA ca.crt -CAkey ca.key -days 1 -extfile equipe.ext -out courte.crt 2> /dev/null
openssl verify -CAfile ca.crt courte.crt
openssl verify -CAfile ca.crt -attime "$(date -d '+3 days' +%s)" courte.crt
```

```text
courte.crt: OK
error 10 at 0 depth lookup: certificate has expired
```

Aujourd'hui `OK`. Dans trois jours : `certificate has expired`. `-attime` simule une autre date.

## 🧹 Nettoyage

```bash
cd
rm -r essai-signature
```

Le dossier d'essai a disparu, avec les clés d'essai.

## 🎯 Le challenge

À vous : écrire un vérificateur qui n'accepte que la bonne signature, avec la bonne identité, rattachée à la CA.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-signature-identite
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-signature-identite
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-signature-identite
```
