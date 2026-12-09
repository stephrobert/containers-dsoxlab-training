# Exporter une image sans Docker

`skopeo` copie des images d'un endroit à un autre sans démon. Il sert à préparer une livraison pour un site sans réseau.

Page associée : [Exporter une image sans démon avec Skopeo](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/exporter-sans-demon-avec-skopeo/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-exporter-sans-demon
```

Le lab prépare ses fichiers dans `/opt/dsoxlab-images-exporter-sans-demon`. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🔭 1. Regarder une image sans la télécharger

```bash
mkdir essai-export
cd essai-export
```

Tout se passe dans un dossier d'essai.

```bash
skopeo inspect --no-tags docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
```

```text
    "Name": "docker.io/library/alpine",
    "Digest": "sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a",
    "Architecture": "amd64",
    "Os": "linux",
            "Digest": "sha256:7b229517ed222597277036d94892173207d01a731ab3a88eeb1de2e963a2c788",
```

`docker://` désigne un registre. On lit les informations de l'image, rien n'est installé.

## 📦 2. Faire une archive que Docker charge

```bash
skopeo copy -q docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a docker-archive:livraison.tar:essai-livre:1
ls -l livraison.tar
```

```text
-rw-r--r-- 1 ansible ansible 8717312 Dec  9 04:28 livraison.tar
```

Le format s'écrit avant les `:`, puis le fichier, puis le **nom** que portera l'image. N'oubliez pas ce nom.

## ▶️ 3. Vérifier à l'arrivée

```bash
docker load -i livraison.tar
docker run --rm --network none essai-livre:1 cat /etc/alpine-release
```

```text
Loaded image: essai-livre:1
3.24.3
```

## 🗃️ 4. L'autre format : OCI

```bash
skopeo copy -q docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a oci-archive:livraison-oci.tar:essai-oci:1
skopeo inspect oci-archive:livraison-oci.tar
```

```text
    "Digest": "sha256:c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d",
    "Architecture": "amd64",
    "Os": "linux",
            "Digest": "sha256:7b229517ed222597277036d94892173207d01a731ab3a88eeb1de2e963a2c788",
```

`oci-archive` suit le format standard, lu par d'autres outils que Docker.

## 🧱 5. Une archive Docker ne se réécrit pas

```bash
skopeo copy -q docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a docker-archive:livraison.tar:essai-livre:2
```

```text
time="2026-12-09T04:28:21Z" level=fatal msg="initializing destination docker-archive:livraison.tar:docker.io/library/essai-livre:2: docker-archive doesn't support modifying existing images"
```

Pour recommencer, supprimez le fichier d'abord.

## 🩹 6. Repérer une archive abîmée

```bash
head -c 2000000 livraison.tar > coupee.tar
docker load -i coupee.tar
```

```text
failed to ingest "75c137aedfb2....tar": short read: expected 8709632 bytes but got 1999488: unexpected EOF
```

`head -c` garde le début du fichier, comme un transfert interrompu. Chargez toujours une livraison pour la vérifier.

## 🧹 Nettoyage

```bash
docker rmi essai-livre:1
cd
rm -r essai-export
```

L'image et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : préparer trois archives pour un site sans registre.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-exporter-sans-demon
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-exporter-sans-demon
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-exporter-sans-demon
```
