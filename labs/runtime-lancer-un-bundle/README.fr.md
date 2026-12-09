# Lancer un conteneur avec runc

Un **bundle** est un dossier avec un `config.json` et un `rootfs`. `runc` sait lancer un conteneur depuis lui, sans Docker.

Page associée : [Le runtime OCI : runc](https://www.stephane-robert.info/docs/conteneurisation/runtime-oci/).

## 🔧 Avant de commencer

```bash
dsoxlab run runtime-lancer-un-bundle
```

Vous travaillez sur `oci.lab`, une Debian 13 sans moteur de conteneurs. Le lab prépare `/srv/oci-busybox` pour le challenge : **n'y touchez pas pendant le cours**. Ici, tout se fait dans des dossiers et des objets `essai-*`.

Sorties relevées avec runc 1.5.2, umoci 0.4.7 et skopeo sur une Debian 13, le 9 décembre 2026. Les numéros de processus seront différents chez vous.

## 📥 1. Une image dans un dossier

```bash
mkdir essai-runc
cd essai-runc
```

Tout se passe dans un dossier d'essai.

```bash
skopeo copy docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a oci:img:alpine > /dev/null 2>&1
ls img
```

```text
blobs
index.json
oci-layout
```

On récupère une image Alpine au format OCI, comme dans le cours précédent.

## 📦 2. En tirer un bundle

```bash
sudo umoci unpack --image img:alpine bundle
sudo chmod 755 bundle
ls bundle
```

```text
config.json
rootfs
sha256_c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d.mtree
umoci.json
```

`umoci unpack` déroule l'image en un bundle : le `rootfs` (les fichiers) et le `config.json` (comment lancer). Il réserve le dossier à root ; `chmod 755` nous laisse le lire.

## 🔍 3. Lire la configuration

```bash
jq '.process.args, .hostname, .root' bundle/config.json
```

```text
[
  "/bin/sh"
]
"umoci-default"
{
  "path": "rootfs"
}
```

Par défaut, le conteneur lance `/bin/sh`, porte le nom de machine `umoci-default`, et aucune ligne ne met sa racine en lecture seule.

## ✏️ 4. Changer la configuration

```bash
sudo chown $USER bundle/config.json
jq '.process.args = ["sleep", "infinity"] | .hostname = "essai-veille" | .root.readonly = true | .process.terminal = false' bundle/config.json > config.neuf
cp config.neuf bundle/config.json
```

`jq` réécrit quatre champs : la commande, le nom de machine, la racine en lecture seule, et `terminal` à `false` (indispensable pour un conteneur détaché).

## ▶️ 5. Lancer le conteneur

```bash
sudo runc run --detach --bundle bundle essai-veilleur
sudo runc list
```

```text
ID               PID         STATUS      BUNDLE                            CREATED                          OWNER
essai-veilleur   49194       running     /home/ansible/essai-runc/bundle   2026-12-09T05:06:09.996624017Z   root
```

`--detach` rend la main tout de suite. `runc list` montre le conteneur `essai-veilleur` en cours d'exécution.

## 🔬 6. Vérifier de l'intérieur

```bash
sudo runc exec essai-veilleur hostname
```

```text
essai-veille
```

`runc exec` lance une commande dans le conteneur : il porte bien le nom demandé.

```bash
sudo runc exec essai-veilleur touch /fichier
```

```text
touch: /fichier: Read-only file system
```

Écriture refusée : la racine est en lecture seule.

## 🛑 7. L'arrêter et le supprimer

```bash
sudo runc kill essai-veilleur KILL
sleep 1
sudo runc list
```

```text
ID               PID         STATUS      BUNDLE                            CREATED                          OWNER
essai-veilleur   0           stopped     /home/ansible/essai-runc/bundle   2026-12-09T05:06:09.996624017Z   root
```

Après l'arrêt, le conteneur reste dans la liste, en état `stopped`, et garde son identifiant.

```bash
sudo runc delete essai-veilleur
sudo runc list
```

```text
ID          PID         STATUS      BUNDLE      CREATED     OWNER
```

`runc delete` le retire pour de bon : la liste est vide, et l'identifiant est libre.

## 🧹 Nettoyage

```bash
cd
sudo rm -r essai-runc
```

Le dossier d'essai a disparu.

## 🎯 Le challenge

À vous : un conteneur `veilleur` détaché, lancé par runc depuis une image fournie, racine en lecture seule.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge runtime-lancer-un-bundle
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run runtime-lancer-un-bundle
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check runtime-lancer-un-bundle
```
