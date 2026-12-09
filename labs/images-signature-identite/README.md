# Check who signed an archive

A checksum detects a changed file but identifies nobody. A **signature** proves a specific key signed these bytes, and a **certificate** ties that key to an identity.

Related page: [Check what an image contains and who signed it](https://www.stephane-robert.info/en/docs/docker/check-what-an-image-contains-and-who-signed-it/).

## 🔧 Before you start

```bash
dsoxlab run images-signature-identite
```

The lab prepares a service in `/opt/lab-image-signature`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔢 1. A checksum is not enough

```bash
mkdir essai-signature
cd essai-signature
```

Everything happens in a practice folder.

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

Someone changed the parcel **and** republished the checksum: the check says `OK`. A checksum proves the file did not change since it was computed, not who computed it.

## ✍️ 2. Sign and verify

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

`equipe.key` is the private key: it stays secret. `equipe.pub` is the public key: it is shared. We sign with the private one and verify with the public one.

## 🩹 3. One byte changes

```bash
echo autre > colis.txt
openssl dgst -sha256 -verify equipe.pub -signature colis.sig colis.txt
echo "code : $?"
```

```text
Verification failure
code : 1
```

`Verification failure`, code `1`. The signature only holds for the exact bytes that were signed.

```bash
echo livraison > colis.txt
```

## 🎭 4. Another key signs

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

The signature is well formed, but it does not come from the team's key: refused.

## 🏛️ 5. An authority vouches for the identity

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 30 -subj /CN=essai-ca 2> /dev/null
```

The **CA** (certificate authority) is the one we trust. Its `ca.crt` certificate is the root.

```bash
openssl req -new -key equipe.key -subj /CN=equipe -out equipe.csr
echo 'subjectAltName=URI:spiffe://essai/equipe' > equipe.ext
openssl x509 -req -in equipe.csr -CA ca.crt -CAkey ca.key -days 10 -extfile equipe.ext -out equipe.crt 2>&1 | tail -1
```

```text
subject=CN=equipe
```

The CA signs the team's key and attaches the identity `spiffe://essai/equipe`.

```bash
openssl verify -CAfile ca.crt equipe.crt
openssl x509 -in equipe.crt -noout -ext subjectAltName
```

```text
equipe.crt: OK
X509v3 Subject Alternative Name:
    URI:spiffe://essai/equipe
```

`OK`: the certificate does lead back to the CA. Then we read the identity it carries.

## 🪪 6. A certificate nobody signed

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

The fake certificate shows the same identity but signed itself: it does not lead back to the CA, so refused.

## 👤 7. Valid, but the wrong identity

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

This certificate is valid for the CA, but the identity is `stagiaire`. The chain is not enough: the identity must also be compared, word for word, with the one we approve.

## ⌛ 8. An expired certificate

```bash
openssl x509 -req -in equipe.csr -CA ca.crt -CAkey ca.key -days 1 -extfile equipe.ext -out courte.crt 2> /dev/null
openssl verify -CAfile ca.crt courte.crt
openssl verify -CAfile ca.crt -attime "$(date -d '+3 days' +%s)" courte.crt
```

```text
courte.crt: OK
error 10 at 0 depth lookup: certificate has expired
```

Today `OK`. In three days: `certificate has expired`. `-attime` simulates another date.

## 🧹 Clean up

```bash
cd
rm -r essai-signature
```

The practice folder is gone, with the practice keys.

## 🎯 The challenge

Your turn: write a verifier that only accepts the right signature, with the right identity, chained to the CA.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-signature-identite
```

Connect again to work:

```bash
dsoxlab run images-signature-identite
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-signature-identite
```
