# Demander un mot de passe sur un registre

Le chiffrement protège le transport, il ne dit pas qui a le droit d'entrer. Pour cela le registre demande un compte.

Page associée : [Servir un registre de confiance, et s'y authentifier](https://www.stephane-robert.info/docs/conteneurs/registres/distribution/).

## 🔧 Avant de commencer

```bash
dsoxlab run registry-authentification
```

Le lab prépare ses fichiers dans `/opt/lab-registry-auth`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📇 1. Créer le fichier des comptes

```bash
mkdir essai-acces
cd essai-acces
```

Tout se passe dans un dossier d'essai.

```bash
mkdir comptes
htpasswd -nbB zoe secret-zoe > comptes/htpasswd
cat comptes/htpasswd
```

```text
zoe:$2y$05$tuXeAt4r1flpeXlUqE31BuA/4wLrlDQu8l0Ff7m51qtkDxYns0h.K
```

`-B` chiffre le mot de passe avec **bcrypt**, le seul format que le registre accepte. `-b` le lit sur la ligne de commande, `-n` affiche au lieu d'écrire.

## 🔐 2. Démarrer un registre protégé

```bash
docker run -d --name essai-auth -p 127.0.0.1:15951:5000 \
  -v ~/essai-acces/comptes:/auth \
  -e REGISTRY_AUTH=htpasswd -e REGISTRY_AUTH_HTPASSWD_REALM=essai \
  -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

Dans un fichier `config.yml`, ces réglages s'écrivent `auth: htpasswd: realm:` et `path:`. Le chemin est celui **vu par le conteneur**.

## 🚫 3. Sans compte, puis avec

```bash
curl -si http://127.0.0.1:15951/v2/
```

```text
HTTP/1.1 401 Unauthorized
Www-Authenticate: Basic realm="essai"
{"errors":[{"code":"UNAUTHORIZED","message":"authentication required","detail":null}]}
```

`401` veut dire « qui êtes-vous ? ».

```bash
curl -si -u zoe:secret-zoe http://127.0.0.1:15951/v2/
```

```text
HTTP/1.1 200 OK
```

`-u` envoie le compte. `200` : accepté.

## 🔑 4. Connecter Docker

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

`--password-stdin` lit le mot de passe sans qu'il apparaisse dans la liste des commandes. `--config` range la connexion dans un dossier à part.

## 📤 5. Publier avec cette connexion

```bash
docker tag alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a 127.0.0.1:15951/essai:1
docker --config ~/essai-acces/client push -q 127.0.0.1:15951/essai:1
```

```text
127.0.0.1:15951/essai:1

 Info -> Not all multiplatform-content is present and only the available single-platform image was pushed
         sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a -> sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d
```

## 👀 6. La connexion n'est pas chiffrée sur le disque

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

La valeur `auth` est seulement codée : n'importe qui peut la relire. Déconnectez-vous quand vous avez fini.

```bash
docker --config ~/essai-acces/client logout 127.0.0.1:15951
```

```text
Removing login credentials for 127.0.0.1:15951
```

## 🧹 Nettoyage

```bash
docker rm -f essai-auth
docker rmi 127.0.0.1:15951/essai:1
cd
rm -r essai-acces
```

Le registre, l'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un registre en HTTPS accepte encore tout le monde.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge registry-authentification
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run registry-authentification
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check registry-authentification
```
