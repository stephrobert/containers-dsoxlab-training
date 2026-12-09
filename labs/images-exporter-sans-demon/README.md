# Export an image without Docker

`skopeo` copies images from one place to another without a daemon. It prepares deliveries for a site with no network.

Related page: [Export an image without a daemon with Skopeo](https://www.stephane-robert.info/en/docs/docker/export-an-image-without-a-daemon-with-skopeo/).

## 🔧 Before you start

```bash
dsoxlab run images-exporter-sans-demon
```

The lab prepares its files in `/opt/dsoxlab-images-exporter-sans-demon`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔭 1. Look at an image without downloading it

```bash
mkdir essai-export
cd essai-export
```

Everything happens in a practice folder.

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

`docker://` names a registry. We read the image information, nothing is installed.

## 📦 2. Make an archive Docker can load

```bash
skopeo copy -q docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a docker-archive:livraison.tar:essai-livre:1
ls -l livraison.tar
```

```text
-rw-r--r-- 1 ansible ansible 8717312 Dec  9 04:28 livraison.tar
```

The format comes before the `:`, then the file, then the **name** the image will carry. Do not forget that name.

## ▶️ 3. Check on arrival

```bash
docker load -i livraison.tar
docker run --rm --network none essai-livre:1 cat /etc/alpine-release
```

```text
Loaded image: essai-livre:1
3.24.3
```

## 🗃️ 4. The other format: OCI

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

`oci-archive` follows the standard format, read by tools other than Docker.

## 🧱 5. A Docker archive cannot be rewritten

```bash
skopeo copy -q docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a docker-archive:livraison.tar:essai-livre:2
```

```text
time="2026-12-09T04:28:21Z" level=fatal msg="initializing destination docker-archive:livraison.tar:docker.io/library/essai-livre:2: docker-archive doesn't support modifying existing images"
```

To start again, delete the file first.

## 🩹 6. Spot a damaged archive

```bash
head -c 2000000 livraison.tar > coupee.tar
docker load -i coupee.tar
```

```text
failed to ingest "75c137aedfb2....tar": short read: expected 8709632 bytes but got 1999488: unexpected EOF
```

`head -c` keeps the beginning of the file, like an interrupted transfer. Always load a delivery to check it.

## 🧹 Clean up

```bash
docker rmi essai-livre:1
cd
rm -r essai-export
```

The practice image and folder are gone.

## 🎯 The challenge

Your turn: prepare three archives for a site with no registry.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-exporter-sans-demon
```

Connect again to work:

```bash
dsoxlab run images-exporter-sans-demon
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-exporter-sans-demon
```
