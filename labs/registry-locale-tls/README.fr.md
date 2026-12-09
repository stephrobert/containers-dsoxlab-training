# Chiffrer un registre et lui faire confiance

Docker refuse un registre distant sans **TLS** (le chiffrement du HTTPS). Le registre présente un certificat, et Docker doit connaître l'autorité qui l'a signé.

Page associée : [Servir un registre de confiance, et s'y authentifier](https://www.stephane-robert.info/docs/conteneurs/registres/distribution/).

## 🔧 Avant de commencer

```bash
dsoxlab run registry-locale-tls
```

Le lab prépare ses fichiers dans `/opt/lab-registry-tls`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔓 1. Un registre sans chiffrement est refusé

```bash
mkdir essai-tls
cd essai-tls
```

Tout se passe dans un dossier d'essai.

```bash
HOTE=$(hostname -I | cut -d' ' -f1)
echo $HOTE
```

```text
10.10.120.11
```

`HOTE` retient l'adresse réseau de la machine.

```bash
docker run -d --name essai-reg -p 15950:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

```bash
docker pull $HOTE:15950/essai:1
```

```text
Error response from daemon: failed to resolve reference "10.10.120.11:15950/essai:1": failed to do request: Head "https://10.10.120.11:15950/v2/essai/manifests/1": http: server gave HTTP response to HTTPS client
```

Docker veut parler HTTPS, le registre répond en HTTP.

## 🏛️ 2. Créer une autorité

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -keyout autorite.key -out autorite.crt -subj /CN=autorite-essai
```

`-x509` produit directement un certificat, `-nodes` laisse la clé sans mot de passe. C'est pour l'exercice.

## 🪪 3. Signer le certificat du registre

```bash
openssl req -newkey rsa:2048 -nodes -keyout serveur.key -out serveur.csr -subj "/CN=$HOTE"
echo "subjectAltName=IP:$HOTE" > noms.txt
openssl x509 -req -in serveur.csr -CA autorite.crt -CAkey autorite.key -CAcreateserial -days 2 -extfile noms.txt -out serveur.crt
chmod 644 serveur.key
```

`subjectAltName` dit pour quelle adresse ou quel nom le certificat est valable. Sans lui, il est refusé.

## 🔒 4. Démarrer le registre en HTTPS

```bash
docker rm -f essai-reg
docker run -d --name essai-reg -p 15950:5000 -v ~/essai-tls:/certs:ro \
  -e REGISTRY_HTTP_TLS_CERTIFICATE=/certs/serveur.crt \
  -e REGISTRY_HTTP_TLS_KEY=/certs/serveur.key registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

Les deux variables `-e` donnent le certificat et sa clé. Dans un fichier `config.yml`, ce sont les lignes `http: tls: certificate:` et `key:`.

```bash
docker pull $HOTE:15950/essai:1
```

```text
Error response from daemon: failed to resolve reference "10.10.120.11:15950/essai:1": failed to do request: Head "https://10.10.120.11:15950/v2/essai/manifests/1": tls: failed to verify certificate: x509: certificate signed by unknown authority
```

`unknown authority` : Docker ne connaît pas encore votre autorité.

## 🤝 5. Déclarer l'autorité à Docker

```bash
sudo mkdir -p /etc/docker/certs.d/$HOTE:15950
sudo cp autorite.crt /etc/docker/certs.d/$HOTE:15950/
```

Le dossier porte le nom exact du registre, port compris. Le fichier doit finir par `.crt`. Inutile de redémarrer Docker.

```bash
docker pull $HOTE:15950/essai:1
```

```text
Error response from daemon: failed to resolve reference "10.10.120.11:15950/essai:1": 10.10.120.11:15950/essai:1: not found
```

`not found` est un succès : la connexion est acceptée, l'image n'existe simplement pas.

## ⛓️ 6. Vérifier comme un client

```bash
curl -s --cacert autorite.crt https://$HOTE:15950/v2/
```

```text
{}
```

`{}` : le certificat est vérifié.

```bash
cat serveur.crt autorite.crt > chaine.crt
grep -c BEGIN chaine.crt
```

```text
2
```

Parfois une autorité **intermédiaire** signe le certificat. Le serveur doit alors présenter son certificat suivi de celui de l'intermédiaire, collés dans un seul fichier comme ici. La racine, elle, reste chez le client.

## 🧹 Nettoyage

```bash
docker rm -f essai-reg
sudo rm -r /etc/docker/certs.d/$HOTE:15950
cd
rm -r essai-tls
```

Le registre, le certificat déclaré et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : servir le registre du lab en HTTPS, avec une autorité intermédiaire.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge registry-locale-tls
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run registry-locale-tls
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check registry-locale-tls
```
