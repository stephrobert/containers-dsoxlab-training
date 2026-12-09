# Run a container with runc

A **bundle** is a folder with a `config.json` and a `rootfs`. `runc` can run a container from it, without Docker.

Related page: [The OCI runtime: runc](https://www.stephane-robert.info/en/docs/docker/oci-runtime-runc/).

## 🔧 Before you start

```bash
dsoxlab run runtime-lancer-un-bundle
```

You work on `oci.lab`, a Debian 13 with no container engine. The lab prepares `/srv/oci-busybox` for the challenge: **do not touch it during the course**. Here everything happens in `essai-*` folders and objects.

Outputs captured with runc 1.5.2, umoci 0.4.7 and skopeo on a Debian 13, on 9 December 2026. Process numbers will differ.

## 📥 1. An image in a folder

```bash
mkdir essai-runc
cd essai-runc
```

Everything happens in a practice folder.

```bash
skopeo copy docker://docker.io/library/alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a oci:img:alpine > /dev/null 2>&1
ls img
```

```text
blobs
index.json
oci-layout
```

We fetch an Alpine image in OCI format, as in the previous course.

## 📦 2. Unpack a bundle

```bash
sudo umoci unpack --image img:alpine bundle
sudo chmod 755 bundle
ls bundle
```

```text
config.json
rootfs
sha256_c26612752c78b18faacd63c7d50f4592c2e7b0f25e0e20e82bd74e465c57ab0d.mtree
umoci.json
```

`umoci unpack` unrolls the image into a bundle: the `rootfs` (files) and the `config.json` (how to run). It reserves the folder for root; `chmod 755` lets us read it.

## 🔍 3. Read the configuration

```bash
jq '.process.args, .hostname, .root' bundle/config.json
```

```text
[
  "/bin/sh"
]
"umoci-default"
{
  "path": "rootfs"
}
```

By default the container runs `/bin/sh`, has the host name `umoci-default`, and nothing makes its root read-only.

## ✏️ 4. Change the configuration

```bash
sudo chown $USER bundle/config.json
jq '.process.args = ["sleep", "infinity"] | .hostname = "essai-veille" | .root.readonly = true | .process.terminal = false' bundle/config.json > config.neuf
cp config.neuf bundle/config.json
```

`jq` rewrites four fields: the command, the host name, a read-only root, and `terminal` set to `false` (required for a detached container).

## ▶️ 5. Run the container

```bash
sudo runc run --detach --bundle bundle essai-veilleur
sudo runc list
```

```text
ID               PID         STATUS      BUNDLE                            CREATED                          OWNER
essai-veilleur   49194       running     /home/ansible/essai-runc/bundle   2026-12-09T05:06:09.996624017Z   root
```

`--detach` returns immediately. `runc list` shows the `essai-veilleur` container running.

## 🔬 6. Check from the inside

```bash
sudo runc exec essai-veilleur hostname
```

```text
essai-veille
```

`runc exec` runs a command in the container: it does carry the requested name.

```bash
sudo runc exec essai-veilleur touch /fichier
```

```text
touch: /fichier: Read-only file system
```

Write refused: the root is read-only.

## 🛑 7. Stop and delete it

```bash
sudo runc kill essai-veilleur KILL
sleep 1
sudo runc list
```

```text
ID               PID         STATUS      BUNDLE                            CREATED                          OWNER
essai-veilleur   0           stopped     /home/ansible/essai-runc/bundle   2026-12-09T05:06:09.996624017Z   root
```

After stopping, the container stays in the list, in `stopped` state, and keeps its identifier.

```bash
sudo runc delete essai-veilleur
sudo runc list
```

```text
ID          PID         STATUS      BUNDLE      CREATED     OWNER
```

`runc delete` removes it for good: the list is empty and the identifier is free.

## 🧹 Clean up

```bash
cd
sudo rm -r essai-runc
```

The practice folder is gone.

## 🎯 The challenge

Your turn: a detached `veilleur` container, run by runc from a provided image, with a read-only root.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge runtime-lancer-un-bundle
```

Connect again to work:

```bash
dsoxlab run runtime-lancer-un-bundle
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check runtime-lancer-un-bundle
```
