# Build for amd64 and arm64

A compiled program only runs on the processor type it was made for. **Cross-compiling** means producing on your machine the program of another one.

Related page: [Build an image for several architectures](https://www.stephane-robert.info/en/docs/docker/build-an-image-for-several-architectures/).

## 🔧 Before you start

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

The lab prepares a project in `/opt/lab-croise/appli` and a registry. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. A small Go program

```bash
mkdir essai-croise
cd essai-croise
```

Everything happens in a practice folder.

This file names the program.

```bash
nano go.mod
```

```text
module essai/bonjour

go 1.27
```

The program prints the architecture it was compiled for.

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

## 🏭 2. Prepare a builder and a registry

```bash
docker run -d --name essai-registre -p 127.0.0.1:5056:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
```

A **registry** is the server where images are published.

```bash
docker buildx create --name essai-croise --driver docker-container \
  --driver-opt network=host --driver-opt image=moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c
```

```text
essai-croise
```

This builder can produce several architectures. `network=host` lets it reach the local registry.

## 🪤 3. The trap

`--platform=$BUILDPLATFORM` runs the compilation on your machine processor. Nothing tells Go whom to compile for.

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

`--platform` lists both targets, `--push` publishes. The build succeeds.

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

We pull the program out of the arm64 variant and `file` identifies it: it is an `x86-64` program, so amd64. The image is wrong.

## 🎯 4. Tell Go the target

BuildKit fills `TARGETARCH` with the requested architecture. `GOARCH` passes it to Go.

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

This time it is `ARM aarch64`.

## 📇 5. See both variants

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

One name, a list pointing to one image per architecture. Docker takes the one of the machine.

## ▶️ 6. Run the right variant

```bash
docker run --rm --pull=always -q 127.0.0.1:5056/essai/bonjour:2
```

```text
bonjour depuis amd64
```

## 🧹 Clean up

```bash
docker buildx rm essai-croise
docker rm -f essai-registre
cd
rm -r essai-croise
docker rmi 127.0.0.1:5056/essai/bonjour:1 127.0.0.1:5056/essai/bonjour:2
```

The practice builder, registry, images and folder are gone.

## 🎯 The challenge

Your turn: the arm64 variant carries an amd64 program.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-compiler-en-croise-multi-architecture
```

Connect again to work:

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-compiler-en-croise-multi-architecture
```
