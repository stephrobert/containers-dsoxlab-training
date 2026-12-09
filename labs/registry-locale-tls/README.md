# Encrypt a registry and trust it

Docker rejects a remote registry without **TLS** (the encryption of HTTPS). The registry shows a certificate, and Docker must know the authority that signed it.

Related page: [Serve a trusted registry, and log in to it](https://www.stephane-robert.info/en/docs/docker/serve-a-trusted-registry/).

## 🔧 Before you start

```bash
dsoxlab run registry-locale-tls
```

The lab prepares its files in `/opt/lab-registry-tls`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔓 1. An unencrypted registry is refused

```bash
mkdir essai-tls
cd essai-tls
```

Everything happens in a practice folder.

```bash
HOTE=$(hostname -I | cut -d' ' -f1)
echo $HOTE
```

```text
10.10.120.11
```

`HOTE` keeps the network address of the machine.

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

Docker wants HTTPS, the registry answers in HTTP.

## 🏛️ 2. Create an authority

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -keyout autorite.key -out autorite.crt -subj /CN=autorite-essai
```

`-x509` produces a certificate directly, `-nodes` leaves the key without passphrase. Practice only.

## 🪪 3. Sign the registry certificate

```bash
openssl req -newkey rsa:2048 -nodes -keyout serveur.key -out serveur.csr -subj "/CN=$HOTE"
echo "subjectAltName=IP:$HOTE" > noms.txt
openssl x509 -req -in serveur.csr -CA autorite.crt -CAkey autorite.key -CAcreateserial -days 2 -extfile noms.txt -out serveur.crt
chmod 644 serveur.key
```

`subjectAltName` says which address or name the certificate is valid for. Without it, it is rejected.

## 🔒 4. Start the registry in HTTPS

```bash
docker rm -f essai-reg
docker run -d --name essai-reg -p 15950:5000 -v ~/essai-tls:/certs:ro \
  -e REGISTRY_HTTP_TLS_CERTIFICATE=/certs/serveur.crt \
  -e REGISTRY_HTTP_TLS_KEY=/certs/serveur.key registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

The two `-e` variables give the certificate and its key. In a `config.yml` file these are `http: tls: certificate:` and `key:`.

```bash
docker pull $HOTE:15950/essai:1
```

```text
Error response from daemon: failed to resolve reference "10.10.120.11:15950/essai:1": failed to do request: Head "https://10.10.120.11:15950/v2/essai/manifests/1": tls: failed to verify certificate: x509: certificate signed by unknown authority
```

`unknown authority`: Docker does not know your authority yet.

## 🤝 5. Declare the authority to Docker

```bash
sudo mkdir -p /etc/docker/certs.d/$HOTE:15950
sudo cp autorite.crt /etc/docker/certs.d/$HOTE:15950/
```

The folder carries the exact registry name, port included. The file must end with `.crt`. No Docker restart needed.

```bash
docker pull $HOTE:15950/essai:1
```

```text
Error response from daemon: failed to resolve reference "10.10.120.11:15950/essai:1": 10.10.120.11:15950/essai:1: not found
```

`not found` is a success: the connection is accepted, the image just does not exist.

## ⛓️ 6. Check like a client

```bash
curl -s --cacert autorite.crt https://$HOTE:15950/v2/
```

```text
{}
```

`{}`: the certificate is verified.

```bash
cat serveur.crt autorite.crt > chaine.crt
grep -c BEGIN chaine.crt
```

```text
2
```

Sometimes an **intermediate** authority signs the certificate. The server must then present its certificate followed by the intermediate one, joined in a single file as here. The root stays on the client.

## 🧹 Clean up

```bash
docker rm -f essai-reg
sudo rm -r /etc/docker/certs.d/$HOTE:15950
cd
rm -r essai-tls
```

The practice registry, declared certificate and folder are gone.

## 🎯 The challenge

Your turn: serve the lab registry in HTTPS, with an intermediate authority.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge registry-locale-tls
```

Connect again to work:

```bash
dsoxlab run registry-locale-tls
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check registry-locale-tls
```
