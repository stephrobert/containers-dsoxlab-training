# Lire et vérifier une image à la main

Une image OCI est un dossier : un index, des manifestes, des couches. Chaque fichier porte comme nom l'empreinte de son contenu, ce qui permet de tout vérifier soi-même.

Page associée : [Lire une image OCI](https://www.stephane-robert.info/docs/conteneurisation/lire-image-oci/).

## 🔧 Avant de commencer

```bash
dsoxlab run image-lire-a-la-main
```

Vous travaillez sur `oci.lab`, une Debian 13 sans moteur de conteneurs. Le lab prépare `/srv/suspect` pour le challenge : **n'y touchez pas pendant le cours**. Ici, tout se fait dans des dossiers et des objets `essai-*`.

Sorties relevées avec skopeo et jq sur une Debian 13, le 9 décembre 2026. Les empreintes dépendent de l'image copiée ; ici, une Alpine 3.24.3.

## 📥 1. Copier une image dans un dossier

```bash
mkdir essai-image
cd essai-image
```

Tout se passe dans un dossier d'essai.

```bash
skopeo copy docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a oci:etal:3.24.3 > /dev/null 2>&1
ls etal
```

```text
blobs
index.json
oci-layout
```

`skopeo copy` télécharge l'image depuis le registre vers un dossier au format OCI. Le `@sha256:…` désigne l'image exacte, pas un tag qui peut bouger.

## 📖 2. Lire l'index

```bash
jq . etal/oci-layout etal/index.json
```

```text
{
  "imageLayoutVersion": "1.0.0"
}
{
  "schemaVersion": 2,
  "manifests": [
    {
      "mediaType": "application/vnd.oci.image.manifest.v1+json",
      "digest": "sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d",
      "size": 1022,
      "annotations": {
        "org.opencontainers.image.ref.name": "3.24.3"
      }
    }
  ]
}
```

`oci-layout` donne la version du format. `index.json` liste les images du dossier et pointe vers chaque manifeste par son digest. `jq .` met le JSON en forme.

## 📜 3. Lire le manifeste

```bash
skopeo inspect --raw oci:etal:3.24.3 | jq .
```

```text
{
  "schemaVersion": 2,
  "mediaType": "application/vnd.oci.image.manifest.v1+json",
  "config": {
    "mediaType": "application/vnd.oci.image.config.v1+json",
    "digest": "sha256:b92841763c5c2140a20eeb2a44e94ebb0e80fd51d9d6b5895ea72fa999525d68",
    "size": 611
  },
  "layers": [
    {
      "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip",
      "digest": "sha256:7b229517ed222597277036d94892173207d01a731ab3a88eeb1de2e963a2c788",
      "size": 3853109
    }
  ],
  "annotations": {
    "com.docker.official-images.bashbrew.arch": "amd64",
    "org.opencontainers.image.base.name": "scratch",
    "org.opencontainers.image.created": "2026-10-21T22:37:09Z",
    "org.opencontainers.image.revision": "5aec467fb81238bae9441eea2edb000655d7044f",
    "org.opencontainers.image.source": "https://github.com/alpinelinux/docker-alpine.git#5aec467fb81238bae9441eea2edb000655d7044f:x86_64",
    "org.opencontainers.image.url": "https://hub.docker.com/_/alpine",
    "org.opencontainers.image.version": "3.24.3"
  }
}
```

Le manifeste liste la configuration de l'image (`config`) et ses couches (`layers`), chacune avec son digest et sa taille.

## 🧮 4. Vérifier les empreintes

```bash
cd etal/blobs/sha256
ls -l
```

```text
total 3772
-rw-r--r-- 1 ansible ansible 3853109 Dec  9 05:05 7b229517ed22...
-rw-r--r-- 1 ansible ansible     611 Dec  9 05:05 b92841763c5c...
-rw-r--r-- 1 ansible ansible    1022 Dec  9 05:05 c26612752c78...
```

Les blobs (index, manifeste, configuration, couches) sont rangés par digest. Le nom du fichier est l'empreinte attendue.

```bash
sha256sum *
```

```text
7b229517ed22...  7b229517ed22...
b92841763c5c...  b92841763c5c...
c26612752c78...  c26612752c78...
```

`sha256sum` recalcule l'empreinte de chaque fichier. Les deux colonnes sont identiques : chaque blob est intact.

## 🕵️ 5. Trouver un blob modifié

```bash
cd ~/essai-image
cp -r etal suspect
cd suspect/blobs/sha256
F=$(ls -S | tail -1)
echo $F
```

```text
b92841763c5c...
```

On copie le dossier, puis on choisit le plus petit blob (`ls -S` trie par taille).

```bash
ls -l $F
printf 'X' | dd of=$F bs=1 count=1 conv=notrunc 2> /dev/null
ls -l $F
```

```text
-rw-r--r-- 1 ansible ansible 611 Dec  9 05:05 b92841763c5c...
-rw-r--r-- 1 ansible ansible 611 Dec  9 05:05 b92841763c5c...
```

On remplace le premier octet par `X`, sans changer la taille. La taille est la même avant et après : elle ne trahit rien.

```bash
sha256sum * | awk '$1 != $2'
```

```text
2ebbc842bfa9...  b92841763c5c...
```

`awk '$1 != $2'` n'affiche que les lignes où l'empreinte calculée diffère du nom. Une seule ressort : c'est le blob modifié.

## 🧹 Nettoyage

```bash
cd
rm -r essai-image
```

Le dossier d'essai a disparu.

## 🎯 Le challenge

À vous : copier une image par son digest, noter le digest de sa version amd64, et retrouver le blob altéré d'un dossier reçu.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge image-lire-a-la-main
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run image-lire-a-la-main
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check image-lire-a-la-main
```
