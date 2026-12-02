# The arm64 variant ships an amd64 binary

The `/opt/lab-croise/appli` context on `docker.lab` builds a small Go program.
When it runs, it prints the architecture it was compiled for and a word
specific to this lab: `GOARCH=amd64 mot=...`.

Its Dockerfile targets two platforms. The compile stage already runs on the
build machine, thanks to `FROM --platform=$BUILDPLATFORM`. But nothing tells Go
which architecture to produce: the `linux/arm64` variant ships an `amd64`
binary, and the build reports nothing.

The arm64 emulation is not installed on this VM, and it must not be: here,
every `RUN` executed under the arm64 platform fails with `exec format error`.

## Mission

Fix the Dockerfile, then publish `127.0.0.1:15322/croise:1.0` to the lab
registry.

- The index carries exactly two variants: `linux/amd64` and `linux/arm64`.
- The `/app` binary of each variant is of its own architecture, and it is
  compiled from the current `main.go`.
- The `linux/amd64` variant prints `GOARCH=amd64 mot=<the word in main.go>`.
- The image rebuilds for both platforms with no emulator.

Do not change `main.go` or `go.mod`. The `dsoxlab-croise-registre` registry
only listens on `127.0.0.1`: leave it as it is.

The default builder only builds several platforms with the containerd image
store. `docker info` tells you which store this VM uses. If the default builder
refuses, create a `docker-container` builder named `dsoxlab-croise`: the lab
cleanup removes it.

## How it is checked

The checks read the index from the registry, pull each variant by its manifest
digest and read the ELF header of its `/app`. They run the amd64 variant. Then
they change the word in `main.go` in a copy of your context, remove the arm64
emulation if it came back, and rebuild both platforms without cache: the arm64
variant must carry an AArch64 binary that contains the new word.
