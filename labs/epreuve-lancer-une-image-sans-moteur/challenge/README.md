# Run an image without an engine

On `oci.lab`, no container engine is installed. You have `skopeo`, `umoci`,
`runc` and `jq`. The reference to run is `docker.io/library/busybox:1.37.0`,
for the `linux/amd64` platform.

Everything happens in `/srv/epreuve`, as root (`sudo -i`).

## What is expected at the end

1. `image/` is an OCI layout holding the `linux/amd64` variant of the
   reference, **copied by digest**, under the tag `livraison`. `digest.txt`
   records, on one line and as `sha256:...`, the digest the layout holds under
   that tag: the one of the **`linux/amd64` manifest**, not the one of the
   index.
2. `blobs.sha256` is a receipt in `sha256sum` format that covers **every
   blob** of `image/`, with paths relative to `image/`. From `image/`,
   `sha256sum -c ../blobs.sha256` passes.
3. `bundle/` is an OCI bundle built from that image.
4. A runc container named `escale` runs in the background from `bundle/`, and
   its host name is `quai-nord`.
5. Its memory is capped at **64 MiB**, and the cap can be read in its cgroup.

## How you are graded

Five checks of equal weight, and **only the final state counts**: two ways to
reach the same state get the same grade. The pass mark is **75 out of 100**.

Hints cost points: `dsoxlab hint`.
