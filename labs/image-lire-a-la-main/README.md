# Read and verify an image by hand

An OCI image is a folder: an index, manifests, layers. Each file is named after the fingerprint of its content, so you can verify everything yourself.

Related page: [Read an OCI image](https://www.stephane-robert.info/en/docs/docker/read-an-oci-image/).

## 🔧 Before you start

```bash
dsoxlab run image-lire-a-la-main
```

You work on `oci.lab`, a Debian 13 with no container engine. The lab prepares `/srv/suspect` for the challenge: **do not touch it during the course**. Here everything happens in `essai-*` folders and objects.

Outputs captured with skopeo and jq on a Debian 13, on 9 December 2026. Fingerprints depend on the copied image; here, an Alpine 3.24.3.

## 📥 1. Copy an image into a folder

```bash
mkdir essai-image
cd essai-image
```

Everything happens in a practice folder.

```bash
skopeo copy docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a oci:etal:3.24.3 > /dev/null 2>&1
ls etal
```

```text
blobs
index.json
oci-layout
```

`skopeo copy` downloads the image from the registry into an OCI-format folder. The `@sha256:…` names the exact image, not a tag that can move.

## 📖 2. Read the index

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

`oci-layout` gives the format version. `index.json` lists the images in the folder and points to each manifest by its digest. `jq .` pretty-prints the JSON.

## 📜 3. Read the manifest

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

The manifest lists the image configuration (`config`) and its layers (`layers`), each with its digest and size.

## 🧮 4. Check the fingerprints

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

The blobs (manifest, configuration, layers) are stored by digest. The file name is the expected fingerprint.

```bash
sha256sum *
```

```text
7b229517ed22...  7b229517ed22...
b92841763c5c...  b92841763c5c...
c26612752c78...  c26612752c78...
```

`sha256sum` recomputes each file's fingerprint. The two columns are identical: every blob is intact.

## 🕵️ 5. Find a modified blob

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

We copy the folder, then pick the smallest blob (`ls -S` sorts by size).

```bash
ls -l $F
printf 'X' | dd of=$F bs=1 count=1 conv=notrunc 2> /dev/null
ls -l $F
```

```text
-rw-r--r-- 1 ansible ansible 611 Dec  9 05:05 b92841763c5c...
-rw-r--r-- 1 ansible ansible 611 Dec  9 05:05 b92841763c5c...
```

We replace the first byte with `X` without changing the size. The size is the same before and after: it betrays nothing.

```bash
sha256sum * | awk '$1 != $2'
```

```text
2ebbc842bfa9...  b92841763c5c...
```

`awk '$1 != $2'` only prints lines where the computed fingerprint differs from the name. Only one stands out: the modified blob.

## 🧹 Clean up

```bash
cd
rm -r essai-image
```

The practice folder is gone.

## 🎯 The challenge

Your turn: copy an image by its digest, note the digest of its amd64 version, and find the tampered blob in a received folder.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge image-lire-a-la-main
```

Connect again to work:

```bash
dsoxlab run image-lire-a-la-main
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check image-lire-a-la-main
```
