# Cross-compile an image for amd64 and arm64

The lesson shows two ways to build an image for a foreign architecture:
emulate the target machine with QEMU, or cross-compile on the build machine.
This course practises the second one, with no emulator at all. You will see
that an arm64 binary does not start on an amd64 machine, build a trap image
whose arm64 variant ships an amd64 binary, fix it with `TARGETOS` and
`TARGETARCH`, publish the index to a local registry, then check the binary of
each variant.

You work in `~/essai-croise`, with a `bonjour` program, an `essai-croise`
builder and an `essai-registre` test registry on port `5056`. The challenge
uses another program, another registry and another image: you will do it on
your own, at the end.

Related page: [Build an image for several architectures](https://www.stephane-robert.info/en/docs/docker/build-an-image-for-several-architectures/).

## 🔧 Before you start

Start the lab:

```bash
dsoxlab run images-compiler-en-croise-multi-architecture
```

You are now connected to `docker.lab`, a Debian 13 `amd64` machine where the
Docker engine runs. The lab removed the arm64 emulation from it. Check it:
`/proc/sys/fs/binfmt_misc/` lists the interpreters the kernel knows, and no
`qemu-aarch64` is in it.

```bash
ls /proc/sys/fs/binfmt_misc/
```

```text
python3.13
register
status
```

Create the trial directory and store the pinned references in variables.
**Keep the same terminal until the cleanup**: the variables only exist in it.

```bash
mkdir -p ~/essai-croise && cd ~/essai-croise
GO=golang:1.27-alpine@sha256:d200d2dd76b03a99b52651fd1325aff7dcd35422c35c01bac56571b0507f3deb
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
BUILDKIT=moby/buildkit@sha256:99368f3e46177c6405b9740e4461d91cee004128daeecca78d4ceac50ec1da5c
REGISTRY=registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
```

Write the trial program. It prints the architecture Go compiled it for:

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

The outputs of this course were recorded on this machine on 2 December
2026, with Docker Engine 29.9.2 and Buildx 0.38.1. The digests change from
one run to the next.

## 🚫 Exercise 1: an arm64 binary does not start on an amd64 machine

Go picks the architecture it produces from two variables: `GOOS` for the
system, `GOARCH` for the processor. Compile the same program twice in the Go
container, which runs as `amd64` like the VM:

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

`file` reads the ELF header: `x86-64` for the first one, `ARM aarch64` for the
second one. `cut -d, -f1-2` only keeps its first two fields, the ones that name
the format and the architecture. Run them on the VM:

```bash
./bonjour-amd64
./bonjour-arm64
```

```text
GOARCH=amd64 bonjour
-bash: ./bonjour-arm64: cannot execute binary file: Exec format error
```

The kernel refuses the second one with `Exec format error`: it cannot run ARM
instructions. This refusal depends neither on Docker nor on the image, it
depends on the binary. An arm64 image that runs a `RUN` step on this VM fails
the same way, since each `RUN` executes a program from the image.

## 🧱 Exercise 2: a builder that can build several platforms

The default builder only builds several platforms at once with the containerd
image store. `docker info` tells you which one this VM uses:

```bash
docker info -f '{{json .DriverStatus}}'
```

```text
[["driver-type","io.containerd.snapshotter.v1"]]
```

A `docker-container` builder builds several platforms whatever the store. It
runs in its own container. Give it the host network with `network=host`:
without this option, `127.0.0.1` would mean its own container, and it would
not reach the registry of exercise 4. The option cannot be changed after
creation.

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

The `Platforms` list holds no `arm64` platform: without an emulator, this
builder can only run a `RUN` step for the x86 processors of the VM. It can
still produce an arm64 image, as long as no `RUN` step runs under arm64.

## 🪤 Exercise 3: the trap, BUILDPLATFORM without GOARCH

`FROM --platform=$BUILDPLATFORM` runs the compile stage on the build machine,
here `amd64`, whatever the target platform. That is what avoids emulation. But
if nothing passes the target to Go, it compiles for the machine. Write this
Dockerfile, then build both platforms to a local output: `--output type=local`
writes the file system of each variant to a directory, with no image and no
registry. `--target binaire` stops the build at the `binaire` stage, based on
`scratch`, which only holds the program: the output is limited to it.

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

The build succeeded, and its `linux_arm64` variant ships an `x86-64` binary.
An image published this way would be labelled arm64 and would fail on its
first start on an ARM machine. The build reports nothing: only reading the
binary shows it.

## 🛠️ Exercise 4: compile for the target with TARGETOS and TARGETARCH

BuildKit gives each target platform the `TARGETOS` and `TARGETARCH` variables.
A stage only sees them once it declares them with `ARG`. Pass them to Go:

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

This time the arm64 variant ships an `ARM aarch64` binary. Both compilations
ran as `amd64`, with no emulator: the BuildKit log labels the second one
`linux/amd64->arm64`, the build machine then the target platform.

Now publish the image to a test registry that only listens on the VM. `--push`
sends the index to the registry, without loading anything locally:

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

The index has four entries: the two variants, and two provenance attestations
marked `unknown/unknown`, which BuildKit adds by default. An attestation
describes a variant; it holds no program.

## 🔍 Exercise 5: read the binary of each published variant

A manifest labelled `arm64` proves nothing about its binary. To check it, pull
the variant by its manifest digest, create a container without starting it,
and copy its binary. `docker create` starts nothing: it also works for a
platform the VM cannot run.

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

The published binary is indeed `ARM aarch64`. Running this variant on the VM,
however, fails as in exercise 1:

```bash
docker run --rm --platform linux/arm64 127.0.0.1:5056/essai/bonjour@$ARM
```

```text
exec /bonjour: exec format error
```

Without an emulator, the VM can build and check an arm64 image, but not run
it. The challenge therefore checks the arm64 variant through its binary, and
only runs the amd64 variant.

## 🧹 Cleanup

Remove the builder, the test registry and the images, then delete the files
one by one: `rmdir` refuses a directory that is not empty, which warns you if
a file escaped the cleanup.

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

Go back to your workstation, then check that the lab is back to its starting
state:

```bash
exit
dsoxlab check
```

The score is 0: you have not touched the challenge yet.

## 🎯 The challenge

Read the brief in [challenge/README.md](challenge/README.md), then do it on
your own, without going back to the commands of this course.
