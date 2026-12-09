# Give each account only the right it needs

A password says **who** you are. **Rights** say what you may do. Here a separate service decides them and hands the registry a **token**.

Related page: [Serve a trusted registry, and log in to it](https://www.stephane-robert.info/en/docs/docker/serve-a-trusted-registry/).

## 🔧 Before you start

```bash
dsoxlab run registry-droits-minimaux
```

The lab prepares its files in `/opt/lab-registry-rights`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔑 1. Borrow the lab keys

```bash
mkdir essai-droits
cd essai-droits
```

Everything happens in a practice folder.

```bash
mkdir cles
sudo cp /opt/lab-registry-rights/certs/server.crt /opt/lab-registry-rights/certs/server.key /opt/lab-registry-rights/certs/jwks.json cles/
sudo chown -R $USER cles
```

The rights service signs tokens with a key, the registry checks them. We copy the lab ones without changing them.

## 📜 2. Write the rights

`users` lists the accounts (passwords `secret-lea` and `secret-noe`, hashed). `acl` says, for an account and a repository, which actions are allowed: `pull` to download, `push` to publish.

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

## 🚀 3. Start both services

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

## ✍️ 4. The publisher publishes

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

Each account has its own login folder so they do not mix.

## 📥 5. The reader downloads but cannot publish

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

`insufficient_scope`: the account is known, the right is missing.

## ✂️ 6. Remove a right

Empty the list for `noe`.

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

The service only reads its file again at restart. A token already issued stays valid until it expires.

## 🧹 Clean up

```bash
docker rm -f essai-droits-auth essai-droits-registre
docker rmi 127.0.0.1:15547/atelier/outil:1 127.0.0.1:15547/atelier/outil:2
cd
rm -rf essai-droits
```

Both practice services, the images and the folder are gone.

## 🎯 The challenge

Your turn: two valid accounts, and neither can deliver the image.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge registry-droits-minimaux
```

Connect again to work:

```bash
dsoxlab run registry-droits-minimaux
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check registry-droits-minimaux
```
