# Require a password on a registry

Encryption protects the transport, it does not say who may enter. For that the registry asks for an account.

Related page: [Serve a trusted registry, and log in to it](https://www.stephane-robert.info/en/docs/docker/serve-a-trusted-registry/).

## 🔧 Before you start

```bash
dsoxlab run registry-authentification
```

The lab prepares its files in `/opt/lab-registry-auth`, with its own registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📇 1. Create the account file

```bash
mkdir essai-acces
cd essai-acces
```

Everything happens in a practice folder.

```bash
mkdir comptes
htpasswd -nbB zoe secret-zoe > comptes/htpasswd
cat comptes/htpasswd
```

```text
zoe:$2y$05$tuXeAt4r1flpeXlUqE31BuA/4wLrlDQu8l0Ff7m51qtkDxYns0h.K
```

`-B` hashes the password with **bcrypt**, the only format the registry accepts. `-b` reads it from the command line, `-n` prints instead of writing.

## 🔐 2. Start a protected registry

```bash
docker run -d --name essai-auth -p 127.0.0.1:15951:5000 \
  -v ~/essai-acces/comptes:/auth \
  -e REGISTRY_AUTH=htpasswd -e REGISTRY_AUTH_HTPASSWD_REALM=essai \
  -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

In a `config.yml` file these settings are `auth: htpasswd: realm:` and `path:`. The path is the one **seen by the container**.

## 🚫 3. Without an account, then with one

```bash
curl -si http://127.0.0.1:15951/v2/
```

```text
HTTP/1.1 401 Unauthorized
Www-Authenticate: Basic realm="essai"
{"errors":[{"code":"UNAUTHORIZED","message":"authentication required","detail":null}]}
```

`401` means « who are you? ».

```bash
curl -si -u zoe:secret-zoe http://127.0.0.1:15951/v2/
```

```text
HTTP/1.1 200 OK
```

`-u` sends the account. `200`: accepted.

## 🔑 4. Log Docker in

```bash
echo secret-zoe > motdepasse.txt
cat motdepasse.txt | docker --config ~/essai-acces/client login -u zoe --password-stdin 127.0.0.1:15951
```

```text

WARNING! Your credentials are stored unencrypted in '/home/ansible/essai-acces/client/config.json'.
Configure a credential helper to remove this warning. See
https://docs.docker.com/go/credential-store/

Login Succeeded
```

`--password-stdin` reads the password without showing it in the command list. `--config` keeps the login in a separate folder.

## 📤 5. Publish with this login

```bash
docker tag alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a 127.0.0.1:15951/essai:1
docker --config ~/essai-acces/client push -q 127.0.0.1:15951/essai:1
```

```text
127.0.0.1:15951/essai:1

 Info -> Not all multiplatform-content is present and only the available single-platform image was pushed
         sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a -> sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d
```

## 👀 6. The login is not encrypted on disk

```bash
cat client/config.json
```

```text
{
	"auths": {
		"127.0.0.1:15951": {
			"auth": "em9lOnNlY3JldC16b2U="
		}
	}
}
```

The `auth` value is only encoded: anyone can read it back. Log out when you are done.

```bash
docker --config ~/essai-acces/client logout 127.0.0.1:15951
```

```text
Removing login credentials for 127.0.0.1:15951
```

## 🧹 Clean up

```bash
docker rm -f essai-auth
docker rmi 127.0.0.1:15951/essai:1
cd
rm -r essai-acces
```

The practice registry, image and folder are gone.

## 🎯 The challenge

Your turn: an HTTPS registry still lets everyone in.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge registry-authentification
```

Connect again to work:

```bash
dsoxlab run registry-authentification
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check registry-authentification
```
