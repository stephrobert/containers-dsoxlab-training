# Donner un secret sans le laisser traîner

Un mot de passe passé par `-e` se retrouve dans `docker inspect`. Monté comme **fichier en lecture seule**, il reste hors de la configuration du conteneur.

Page associée : [Garder un secret hors de l'environnement](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/secrets/).

## 🔧 Avant de commencer

```bash
dsoxlab run secrets-au-runtime
```

Le lab prépare un service dans `/opt/dsoxlab-secrets-au-runtime`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔑 1. Un faux secret

```bash
mkdir essai-jeton
cd essai-jeton
```

Tout se passe dans un dossier d'essai.

```bash
echo jeton-d-essai-4711 > jeton
chmod 600 jeton
ls -l jeton
```

```text
-rw------- 1 ansible ansible 19 Dec  9 04:52 jeton
```

`600` : lisible et modifiable par vous seul.

## 🙈 2. Le mauvais geste : une variable

```bash
docker run -d --name essai-var -e JETON=jeton-d-essai-4711 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-var
```

```text
                "JETON=jeton-d-essai-4711",
```

Le secret est visible par quiconque peut lancer `docker inspect`.

## 📎 3. Le bon geste : un fichier monté

```bash
docker run -d --name essai-fichier -v ~/essai-jeton/jeton:/run/secrets/jeton:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-fichier cat /run/secrets/jeton
```

```text
50208e3b1011...
jeton-d-essai-4711
```

`:ro` : lecture seule. Le programme lit le fichier au démarrage.

## ✋ 4. Il ne peut pas le modifier

```bash
docker exec essai-fichier sh -c 'echo autre > /run/secrets/jeton'
cat jeton
```

```text
sh: can't create /run/secrets/jeton: Read-only file system
jeton-d-essai-4711
```

Écriture refusée, et le fichier source n'a pas bougé.

## 🔍 5. Il n'est pas dans la configuration

```bash
docker inspect essai-fichier | grep -c jeton-d-essai-4711
docker logs essai-fichier | grep -c jeton-d-essai-4711
```

```text
0
0
```

`0` partout : le chemin du fichier apparaît, jamais sa valeur.

## 🧮 6. N'en publier que l'empreinte

```bash
docker exec essai-fichier sha256sum /run/secrets/jeton
```

```text
337918c6fdb6...  /run/secrets/jeton
```

Une empreinte prouve que le programme a bien lu le secret, sans le révéler.

## 🧹 Nettoyage

```bash
docker rm -f essai-var essai-fichier
cd
rm -r essai-jeton
```

Les conteneurs et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service attend son jeton dans un fichier, sans qu'il apparaisse nulle part ailleurs.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge secrets-au-runtime
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run secrets-au-runtime
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check secrets-au-runtime
```
