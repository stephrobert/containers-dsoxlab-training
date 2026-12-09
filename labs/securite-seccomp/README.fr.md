# Interdire un appel au noyau avec seccomp

Un programme demande tout au noyau par des **appels système**. Un profil **seccomp** liste ceux qu'on refuse à un conteneur.

Page associée : [Confiner par profils : seccomp et AppArmor](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/seccomp-et-apparmor/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-seccomp
```

Le lab prépare un service dans `/opt/dsoxlab-securite-seccomp`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔎 1. Voir le filtre par défaut

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	2
```

`2` : un filtre est actif. Docker en applique un par défaut. `0` voudrait dire aucun filtre.

## 📝 2. Écrire un profil

```bash
mkdir essai-appels
cd essai-appels
```

Tout se passe dans un dossier d'essai.

Tout est permis, sauf `mkdir` et `mkdirat` (les deux noms de la création d'un dossier). `SCMP_ACT_ERRNO` répond « refusé » au programme.

```bash
nano profil.json
```

```json
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    {
      "names": ["mkdir", "mkdirat"],
      "action": "SCMP_ACT_ERRNO"
    }
  ]
}
```

## 🚫 3. L'appliquer

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a mkdir /tmp/a
```

```text
mkdir: can't create directory '/tmp/a': Operation not permitted
```

Le chemin du fichier est lu sur votre machine, au lancement.

## ⚖️ 4. Les autres appels passent

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo ok > /tmp/f && cat /tmp/f'
```

```text
ok
```

## 🔬 5. Vérifier le filtre dans le conteneur

```bash
docker run --rm --security-opt seccomp=profil.json alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	2
```

```bash
docker run --rm --security-opt seccomp=unconfined alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a grep Seccomp /proc/1/status
```

```text
Seccomp:	0
```

`unconfined` supprime tout filtre : à éviter. Pour durcir un vrai service, partez d'une copie du profil par défaut de Docker et **ajoutez** un bloc dans `syscalls` pour l'appel à refuser : tout ce que ce profil refusait doit rester refusé.

## 🧹 Nettoyage

```bash
cd
rm -r essai-appels
```

Le dossier d'essai a disparu.

## 🎯 Le challenge

À vous : refuser un seul appel à un service, sans rien affaiblir du reste.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-seccomp
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-seccomp
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-seccomp
```
