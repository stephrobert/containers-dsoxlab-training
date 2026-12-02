# Compiler en croisé une image pour amd64 et arm64

La leçon montre deux façons de construire une image pour une architecture
étrangère : émuler la machine cible avec QEMU, ou compiler en croisé sur la
machine qui construit. Ce cours pratique la seconde, sans aucun émulateur. Vous
allez voir qu'un binaire arm64 ne démarre pas sur une machine amd64, construire
une image piège dont la variante arm64 porte un binaire amd64, la corriger avec
`TARGETOS` et `TARGETARCH`, publier l'index dans un registre local, puis
vérifier le binaire de chaque variante.

Vous travaillez dans `~/essai-croise`, avec un programme `bonjour`, un builder
`essai-croise` et un registre de test `essai-registre` sur le port `5056`. Le
challenge porte sur un autre programme, un autre registre et une autre image :
vous le ferez seul, à la fin.

Page associée : [Construire une image pour plusieurs architectures](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/multi-architecture/).

## 🔧 Avant de commencer

Lancez le lab :

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

Vous êtes maintenant connecté à `docker.lab`, une Debian 13 `amd64` où le
moteur Docker tourne. Le lab y a retiré l'émulation arm64. Vérifiez-le :
`/proc/sys/fs/binfmt_misc/` liste les interpréteurs que le noyau connaît, et
aucun `qemu-aarch64` n'y figure.

```bash
ls /proc/sys/fs/binfmt_misc/
```

```text
python3.13
register
status
```

Créez le répertoire d'essai et rangez les références épinglées dans des
variables. **Gardez le même terminal jusqu'au nettoyage** : les variables
n'existent que dans lui.

```bash
mkdir -p ~/essai-croise && cd ~/essai-croise
GO=golang:1.27-alpine@sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
BUILDKIT=moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c
REGISTRY=registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
```

Écrivez le programme d'essai. Il affiche l'architecture pour laquelle Go l'a
compilé :

```bash
cat > go.mod <<'EOF'
module essai/bonjour

go 1.27
EOF
cat > main.go <<'EOF'
package main

import (
	"fmt"
	"runtime"
)

func main() { fmt.Printf("GOARCH=%s bonjour\n", runtime.GOARCH) }
EOF
ls
```

```text
go.mod
main.go
```

Les sorties de ce cours ont été relevées sur cette machine le 2 décembre
2026, avec Docker Engine 29.9.2 et Buildx 0.38.1. Les digests changent d'un
lancement à l'autre.

## 🚫 Exercice 1 : un binaire arm64 ne démarre pas sur une machine amd64

Go choisit l'architecture qu'il produit avec deux variables : `GOOS` pour le
système, `GOARCH` pour le processeur. Compilez le même programme deux fois dans
le conteneur Go, qui tourne en `amd64` comme la VM :

```bash
docker run --rm -q -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/src" -w /src \
  -e CGO_ENABLED=0 -e GOOS=linux -e GOARCH=amd64 $GO go build -o bonjour-amd64 .
docker run --rm -q -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/src" -w /src \
  -e CGO_ENABLED=0 -e GOOS=linux -e GOARCH=arm64 $GO go build -o bonjour-arm64 .
file bonjour-amd64 bonjour-arm64 | cut -d, -f1-2
```

```text
bonjour-amd64: ELF 64-bit LSB executable, x86-64
bonjour-arm64: ELF 64-bit LSB executable, ARM aarch64
```

`file` lit l'en-tête ELF : `x86-64` pour le premier, `ARM aarch64` pour le
second. `cut -d, -f1-2` ne garde que ses deux premiers champs, ceux qui nomment
le format et l'architecture. Lancez-les sur la VM :

```bash
./bonjour-amd64
./bonjour-arm64
```

```text
GOARCH=amd64 bonjour
-bash: ./bonjour-arm64: cannot execute binary file: Exec format error
```

Le noyau refuse le second avec `Exec format error` : il ne sait pas exécuter
des instructions ARM. Ce refus ne dépend ni de Docker ni de l'image, il dépend
du binaire. Une image arm64 qui lance un `RUN` sur cette VM échoue de la même
façon, puisque chaque `RUN` exécute un programme de l'image.

## 🧱 Exercice 2 : un builder qui sait construire plusieurs plateformes

Le builder par défaut ne construit plusieurs plateformes à la fois qu'avec le
magasin d'images containerd. `docker info` dit lequel cette VM emploie :

```bash
docker info -f '{{json .DriverStatus}}'
```

```text
[["driver-type","io.containerd.snapshotter.v1"]]
```

Un builder `docker-container` construit plusieurs plateformes quel que soit le
magasin. Il tourne dans son propre conteneur. Donnez-lui le réseau de l'hôte
avec `network=host` : sans cette option, `127.0.0.1` désignerait son propre
conteneur, et il ne joindrait pas le registre de l'exercice 4. L'option ne se
change pas après la création.

```bash
docker buildx create --name essai-croise --driver docker-container \
  --driver-opt network=host --driver-opt image=$BUILDKIT
docker buildx inspect essai-croise --bootstrap | grep -E '^(Name|Driver|Platforms):'
```

```text
essai-croise
#1 [internal] booting buildkit
#1 pulling image moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c
#1 pulling image moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c 1.0s done
#1 creating container buildx_buildkit_essai-croise0
#1 creating container buildx_buildkit_essai-croise0 0.7s done
#1 DONE 1.7s
Name:          essai-croise
Driver:        docker-container
Name:                  essai-croise0
Platforms:             linux/amd64, linux/amd64/v2, linux/amd64/v3, linux/386
```

La liste `Platforms` ne contient aucune plateforme `arm64` : sans émulateur,
ce builder ne sait exécuter un `RUN` que pour les processeurs x86 de la VM. Il
peut pourtant produire une image arm64, à condition qu'aucun `RUN` ne tourne
sous arm64.

## 🪤 Exercice 3 : le piège, BUILDPLATFORM sans GOARCH

`FROM --platform=$BUILDPLATFORM` fait tourner l'étape de compilation sur la
machine qui construit, ici `amd64`, quelle que soit la plateforme visée. C'est
ce qui évite l'émulation. Mais si rien ne passe la cible à Go, il compile pour
la machine. Écrivez ce Dockerfile, puis construisez les deux plateformes en
sortie locale : `--output type=local` range le système de fichiers de chaque
variante dans un répertoire, sans image ni registre. `--target binaire` arrête
le build à l'étape `binaire`, partie de `scratch`, qui ne contient que le
programme : la sortie se limite donc à lui.

```bash
cat > Dockerfile.piege <<EOF
FROM --platform=\$BUILDPLATFORM $GO AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -o /out/bonjour .

FROM scratch AS binaire
COPY --from=build /out/bonjour /bonjour

FROM $ALPINE
COPY --from=build /out/bonjour /bonjour
ENTRYPOINT ["/bonjour"]
EOF
docker buildx build --builder essai-croise -q -f Dockerfile.piege --target binaire \
  --platform linux/amd64,linux/arm64 --output type=local,dest=piege .
file piege/linux_amd64/bonjour piege/linux_arm64/bonjour | cut -d, -f1-2
```

```text
piege/linux_amd64/bonjour: ELF 64-bit LSB executable, x86-64
piege/linux_arm64/bonjour: ELF 64-bit LSB executable, x86-64
```

Le build a réussi, et sa variante `linux_arm64` porte un binaire `x86-64`.
Une image publiée ainsi serait étiquetée arm64 et échouerait au premier
lancement sur une machine ARM. Le build ne signale rien : seule la lecture du
binaire le montre.

## 🛠️ Exercice 4 : compiler pour la cible avec TARGETOS et TARGETARCH

BuildKit donne à chaque plateforme visée les variables `TARGETOS` et
`TARGETARCH`. Une étape ne les voit qu'une fois déclarées par `ARG`. Passez-les
à Go :

```bash
cat > Dockerfile <<EOF
FROM --platform=\$BUILDPLATFORM $GO AS build
ARG TARGETOS TARGETARCH
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 GOOS=\$TARGETOS GOARCH=\$TARGETARCH go build -o /out/bonjour .

FROM scratch AS binaire
COPY --from=build /out/bonjour /bonjour

FROM $ALPINE
COPY --from=build /out/bonjour /bonjour
ENTRYPOINT ["/bonjour"]
EOF
docker buildx build --builder essai-croise --progress=plain --target binaire \
  --platform linux/amd64,linux/arm64 --output type=local,dest=croise . 2>&1 \
  | grep -oE 'linux/amd64->arm64 build [0-9]+/[0-9]+' | sort -u
file croise/linux_amd64/bonjour croise/linux_arm64/bonjour | cut -d, -f1-2
```

```text
linux/amd64->arm64 build 4/4
croise/linux_amd64/bonjour: ELF 64-bit LSB executable, x86-64
croise/linux_arm64/bonjour: ELF 64-bit LSB executable, ARM aarch64
```

Cette fois la variante arm64 porte un binaire `ARM aarch64`. Les deux
compilations ont tourné en `amd64`, sans émulateur : le journal de BuildKit
marque la seconde `linux/amd64->arm64`, la machine qui construit puis la
plateforme visée.

Publiez maintenant l'image dans un registre de test qui n'écoute que sur la
VM. `--push` envoie l'index au registre, sans rien charger en local :

```bash
docker run -d -q --name essai-registre -p 127.0.0.1:5056:5000 $REGISTRY
docker buildx build --builder essai-croise -q \
  --platform linux/amd64,linux/arm64 -t 127.0.0.1:5056/essai/bonjour:1.0 --push .
docker buildx imagetools inspect 127.0.0.1:5056/essai/bonjour:1.0
```

```text
737908cb056dc6e7d6b7e2af7ba177315b246a74193d1dcb0f4ddb7fa554c8cd
sha256:c7c22247e906a0c73b1b6d9c4de2d79117f58f9289f51f6776e6255440cd6b50
Name:      127.0.0.1:5056/essai/bonjour:1.0
MediaType: application/vnd.oci.image.index.v1+json
Digest:    sha256:c7c22247e906a0c73b1b6d9c4de2d79117f58f9289f51f6776e6255440cd6b50
           
Manifests: 
  Name:        127.0.0.1:5056/essai/bonjour:1.0@sha256:f068567d5fa881bc37307669883a5ccba25e8f653479816761bd1156dcab7f95
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/amd64
               
  Name:        127.0.0.1:5056/essai/bonjour:1.0@sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/arm64
               
  Name:        127.0.0.1:5056/essai/bonjour:1.0@sha256:cfbf1f6e5105e0174984c752c13523ccbfcdb3eb9daaef35ec1c3454d07b3d2f
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations: 
    vnd.docker.reference.digest: sha256:f068567d5fa881bc37307669883a5ccba25e8f653479816761bd1156dcab7f95
    vnd.docker.reference.type:   attestation-manifest
               
  Name:        127.0.0.1:5056/essai/bonjour:1.0@sha256:399290b13a04deeb093520c82060d2b8987baf076b94282159f2ad693190168e
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations: 
    vnd.docker.reference.digest: sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
    vnd.docker.reference.type:   attestation-manifest
```

L'index compte quatre entrées : les deux variantes, et deux attestations de
provenance marquées `unknown/unknown`, que BuildKit ajoute par défaut. Une
attestation décrit une variante ; elle ne contient aucun programme.

## 🔍 Exercice 5 : lire le binaire de chaque variante publiée

Un manifeste marqué `arm64` ne prouve rien sur son binaire. Pour le vérifier,
tirez la variante par le digest de son manifeste, créez un conteneur sans le
démarrer, et copiez son binaire. `docker create` ne lance rien : il marche
aussi pour une plateforme que la VM ne sait pas exécuter.

```bash
ARM=$(docker buildx imagetools inspect --raw 127.0.0.1:5056/essai/bonjour:1.0 \
  | python3 -c 'import json,sys; print(next(m["digest"] for m in json.load(sys.stdin)["manifests"] if m["platform"]["architecture"] == "arm64"))')
echo "$ARM"
docker pull -q --platform linux/arm64 127.0.0.1:5056/essai/bonjour@$ARM
ID=$(docker create --platform linux/arm64 127.0.0.1:5056/essai/bonjour@$ARM)
docker cp -q "$ID:/bonjour" bonjour-publie
docker rm "$ID"
file bonjour-publie | cut -d, -f1-2
```

```text
sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
127.0.0.1:5056/essai/bonjour@sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
16a3c3e3a27cb297aaa7c3886ba977c33ee1691f6ba804064b0495c08ff1c2ee
bonjour-publie: ELF 64-bit LSB executable, ARM aarch64
```

Le binaire publié est bien `ARM aarch64`. Lancer cette variante sur la VM, en
revanche, échoue comme à l'exercice 1 :

```bash
docker run --rm --platform linux/arm64 127.0.0.1:5056/essai/bonjour@$ARM
```

```text
exec /bonjour: exec format error
```

Sans émulateur, la VM peut construire et vérifier une image arm64, mais pas
l'exécuter. Le challenge vérifie donc la variante arm64 par son binaire, et
n'exécute que la variante amd64.

## 🧹 Nettoyage

Retirez le builder, le registre de test et les images, puis supprimez les
fichiers un par un : `rmdir` refuse un répertoire qui n'est pas vide, ce qui
vous prévient si un fichier a échappé au nettoyage.

```bash
docker buildx rm essai-croise
docker rm -f essai-registre
docker image rm 127.0.0.1:5056/essai/bonjour@$ARM $GO
cd ~/essai-croise
rm -f piege/linux_amd64/bonjour piege/linux_arm64/bonjour
rm -f croise/linux_amd64/bonjour croise/linux_arm64/bonjour
rmdir piege/linux_amd64 piege/linux_arm64 piege croise/linux_amd64 croise/linux_arm64 croise
rm -f go.mod main.go Dockerfile Dockerfile.piege bonjour-amd64 bonjour-arm64 bonjour-publie
cd ~ && rmdir ~/essai-croise
```

```text
essai-croise removed
essai-registre
Untagged: 127.0.0.1:5056/essai/bonjour@sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
Deleted: sha256:7730264650f87f1179e04408064b7dc151e2942a53c0478d36d2be10435f4da0
Untagged: golang@sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb
Deleted: sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb
```

Revenez sur votre poste, puis contrôlez que le lab est revenu à son état de
départ :

```bash
exit
dsoxlab check
```

Le score vaut 0 : vous n'avez pas encore touché au challenge.

## 🎯 Le challenge

Lisez l'énoncé dans [challenge/README.fr.md](challenge/README.fr.md), puis
faites-le seul, sans revenir aux commandes de ce cours.
