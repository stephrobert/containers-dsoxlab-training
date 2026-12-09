# Limiter les fichiers accessibles avec AppArmor

**AppArmor** est un gardien du noyau : un profil liste les fichiers qu'un programme a le droit d'ouvrir. **Ce qui n'est pas écrit est refusé.**

Page associée : [Confiner par profils : seccomp et AppArmor](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/seccomp-et-apparmor/).

## 🔧 Avant de commencer

```bash
dsoxlab run securite-apparmor
```

Le lab prépare un service dans `/opt/dsoxlab-securite-apparmor`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔎 1. Voir le profil par défaut

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a cat /proc/1/attr/current
```

```text
docker-default (enforce)
```

Docker applique `docker-default`, en mode `enforce` (il applique vraiment ses règles).

## 📝 2. Un profil minimal

```bash
mkdir essai-chemins
cd essai-chemins
```

Tout se passe dans un dossier d'essai.

On donne le droit de lancer les programmes et de lire les bibliothèques, puis de lire **seulement** `/notes/public`. Aucune règle `deny` : le reste est refusé par omission.

```bash
nano profil
```

```dockerfile
#include <tunables/global>
profile essai-aa flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  signal (receive) peer=runc,
  /bin/** rix,
  /usr/bin/** rix,
  /lib/** mr,
  /usr/lib/** mr,
  /notes/ r,
  /notes/public r,
}
```

```bash
sudo apparmor_parser -r profil
```

`apparmor_parser -r` charge le profil dans le noyau. Il faut le charger **avant** de lancer un conteneur qui l'utilise.

## 📂 3. Deux fichiers, un seul permis

```bash
mkdir notes
echo ouvert > notes/public
echo cache > notes/secret
```

```bash
docker run --rm --security-opt apparmor=essai-aa -v ~/essai-chemins/notes:/notes:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'cat /notes/public; cat /notes/secret'
```

```text
ouvert
cat: can't open '/notes/secret': Permission denied
```

Le fichier `public` se lit, `secret` est refusé : `Permission denied`.

## 🔬 4. Voir le profil dans le conteneur

```bash
docker run -d --name essai-garde --security-opt apparmor=essai-aa alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-garde
```

```text
        "AppArmorProfile": "essai-aa",
```

Cherchez `AppArmorProfile` : le nom du profil appliqué.

## 🧹 5. Décharger le profil

```bash
docker rm -f essai-garde
sudo apparmor_parser -R profil
sudo aa-status | grep -c essai-aa
```

```text
essai-garde
0
```

`-R` retire le profil du noyau. Le `0` confirme qu'il n'en reste rien.

## 🧹 Nettoyage

```bash
cd
rm -r essai-chemins
```

Le profil et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : un service lit tout ce qu'il veut. Donnez-lui seulement ce qui lui faut.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge securite-apparmor
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run securite-apparmor
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check securite-apparmor
```
