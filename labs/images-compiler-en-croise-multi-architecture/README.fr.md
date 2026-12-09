# Construire pour amd64 et arm64

Un programme compilé ne tourne que sur le type de processeur prévu. **Compiler en croisé**, c'est produire sur votre machine le programme d'une autre.

Page associée : [Construire une image pour plusieurs architectures](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/multi-architecture/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

Le lab prépare un projet dans `/opt/lab-croise/appli` et un registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 📝 1. Un petit programme Go

```bash
mkdir essai-croise
cd essai-croise
```

Tout se passe dans un dossier d'essai.

Ce fichier nomme le programme.

```bash
nano go.mod
```

```text
module essai/bonjour

go 1.27
```

Le programme affiche l'architecture pour laquelle il a été compilé.

```bash
nano main.go
```

```go
package main

import (
	"fmt"
	"runtime"
)

func main() { fmt.Println("bonjour depuis", runtime.GOARCH) }
```

## 🏭 2. Préparer un constructeur et un registre

```bash
docker run -d --name essai-registre -p 127.0.0.1:5056:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
```

Un **registre** est le serveur où l'on publie les images.

```bash
docker buildx create --name essai-croise --driver docker-container \
  --driver-opt network=host --driver-opt image=moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c
```

```text
essai-croise
```

Ce constructeur sait produire plusieurs architectures. `network=host` lui permet de joindre le registre local.

## 🪤 3. Le piège

`--platform=$BUILDPLATFORM` fait tourner la compilation sur le processeur de votre machine. Rien ne dit à Go pour qui compiler.

```bash
nano Dockerfile
```

```dockerfile
FROM --platform=$BUILDPLATFORM golang:1.27-alpine@sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb AS build
ARG TARGETARCH
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -o /bonjour .

FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --from=build /bonjour /bonjour
CMD /bonjour
```

```bash
docker buildx build --builder essai-croise -q --platform linux/amd64,linux/arm64 -t 127.0.0.1:5056/essai/bonjour:1 --push .
```

`--platform` liste les deux cibles, `--push` publie. Le build réussit.

```bash
docker pull -q --platform linux/arm64 127.0.0.1:5056/essai/bonjour:1
docker create --platform linux/arm64 --name essai-arm 127.0.0.1:5056/essai/bonjour:1
docker cp essai-arm:/bonjour binaire-arm
docker rm essai-arm
file binaire-arm
```

```text
binaire-arm: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), statically linked, Go BuildID=xzNF-zd4qonPTnbFZbcY/wGGrWwcZhc6qX6mPdzeI/Y1GJaZa2htMoyaOV2Lls/C2eG_-9_GfEbVMQNnrrV, BuildID[sha1]=2ee731e29691e7338717b3ffe135470be3fd5300, with debug_info, not stripped
```

On sort le programme de la variante arm64 et `file` l'identifie : c'est un programme `x86-64`, donc amd64. L'image est fausse.

## 🎯 4. Dire à Go la cible

BuildKit remplit `TARGETARCH` avec l'architecture demandée. `GOARCH` la transmet à Go.

```bash
nano Dockerfile
```

```dockerfile
FROM --platform=$BUILDPLATFORM golang:1.27-alpine@sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb AS build
ARG TARGETARCH
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 GOARCH=$TARGETARCH go build -o /bonjour .

FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
COPY --from=build /bonjour /bonjour
CMD /bonjour
```

```bash
docker buildx build --builder essai-croise -q --platform linux/amd64,linux/arm64 -t 127.0.0.1:5056/essai/bonjour:2 --push .
```

```bash
docker pull -q --platform linux/arm64 127.0.0.1:5056/essai/bonjour:2
docker create --platform linux/arm64 --name essai-arm 127.0.0.1:5056/essai/bonjour:2
docker cp essai-arm:/bonjour binaire-arm
docker rm essai-arm
file binaire-arm
```

```text
binaire-arm: ELF 64-bit LSB executable, ARM aarch64, version 1 (SYSV), statically linked, Go BuildID=RPD7B93FBMMnyqTpq7j1/Sle2_biOMGj2iIGfB3jy/O5wokGY519kUJXmdSt0L/h3GDWcTOhCYCXqSebJLY, BuildID[sha1]=c0c2635851545c0706580433370223e2550c64a5, with debug_info, not stripped
```

Cette fois c'est `ARM aarch64`.

## 📇 5. Voir les deux variantes

```bash
docker buildx imagetools inspect 127.0.0.1:5056/essai/bonjour:2
```

```text
Name:      127.0.0.1:5056/essai/bonjour:2
MediaType: application/vnd.oci.image.index.v1+json
Digest:    sha256:2e02339e5b75...

Manifests:
  Name:        127.0.0.1:5056/essai/bonjour:2@sha256:7eaf0d0607aa...
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/amd64

  Name:        127.0.0.1:5056/essai/bonjour:2@sha256:f67263095a42...
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/arm64

  Name:        127.0.0.1:5056/essai/bonjour:2@sha256:65b670037ac2...
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations:
    vnd.docker.reference.digest: sha256:7eaf0d0607aa...
    vnd.docker.reference.type:   attestation-manifest

  Name:        127.0.0.1:5056/essai/bonjour:2@sha256:657385b28869...
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations:
    vnd.docker.reference.digest: sha256:f67263095a42...
    vnd.docker.reference.type:   attestation-manifest
```

Un seul nom, une liste qui renvoie vers une image par architecture. Docker prend celle de la machine.

## ▶️ 6. Lancer la bonne variante

```bash
docker run --rm --pull=always -q 127.0.0.1:5056/essai/bonjour:2
```

```text
bonjour depuis amd64
```

## 🧹 Nettoyage

```bash
docker buildx rm essai-croise
docker rm -f essai-registre
cd
rm -r essai-croise
docker rmi 127.0.0.1:5056/essai/bonjour:1 127.0.0.1:5056/essai/bonjour:2
```

Le constructeur, le registre, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : la variante arm64 porte un programme amd64.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-compiler-en-croise-multi-architecture
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-compiler-en-croise-multi-architecture
```
