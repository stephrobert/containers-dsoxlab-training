# Block an image on a reliable inventory

A scan reads the list of an image's packages. If the list is wrong, so is the verdict. This course shows five ways to go wrong, and how to avoid them.

Related page: [Check what an image contains and who signed it](https://www.stephane-robert.info/en/docs/docker/check-what-an-image-contains-and-who-signed-it/).

## 🔧 Before you start

```bash
dsoxlab run image-scan-de-vulnerabilites
```

The lab prepares a service in `/opt/lab-image-scan`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📦 1. Read the packages without running the image

```bash
mkdir essai-preuve
cd essai-preuve
```

Everything happens in a practice folder.

```bash
docker create --name essai-lecture alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a > /dev/null
docker export essai-lecture | tar -xO lib/apk/db/installed > inventaire.txt
grep -c '^P:' inventaire.txt
```

```text
16
```

`docker create` prepares the container without starting it. `docker export` outputs its files, `tar -xO` extracts a single one to the output: the Alpine package database. Here, 16 packages (`P:` lines).

```bash
grep '^P:zlib$' inventaire.txt
echo "code : $?"
```

```text
P:zlib
code : 0
```

`zlib` is in the list. `grep` returns `0` when it finds, `1` otherwise: the code a gate can read.

## 🕳️ 2. A wiped inventory proves nothing

This image removes its package database. The libraries are still there, but the list is gone.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN rm /lib/apk/db/installed
```

```bash
docker build -q -t essai-sans . > /dev/null
docker create --name essai-lecture2 essai-sans > /dev/null
docker export essai-lecture2 | tar -xO lib/apk/db/installed > vide.txt
grep -c '^P:' vide.txt
```

```text
tar: lib/apk/db/installed: Not found in archive
tar: Exiting with failure status due to previous errors
0
```

`tar` reports the file is missing, and `grep` counts `0` packages. A script that only tests “is zlib absent?” would wrongly conclude all is well.

```bash
test -s vide.txt
echo "code : $?"
```

```text
code : 1
```

`test -s` is true if the file is not empty. Code `1`: empty inventory, so **refuse**. Without an inventory, we do not know.

## 🔢 3. Compare versions

```bash
printf '3.0.9\n3.0.17\n' | sort
printf '3.0.9\n3.0.17\n' | sort -V
```

```text
3.0.17
3.0.9
3.0.9
3.0.17
```

Sorted as text, `3.0.17` comes before `3.0.9`. `sort -V` compares the numbers: that is the one to use for versions.

## 🚪 4. Do not lose the refusal

A minimal gate: it prints the reason and refuses with code `1`.

```bash
nano barriere.sh
```

```bash
echo "paquet interdit : zlib"
exit 1
```

```bash
bash barriere.sh | tee rapport.txt
echo "code : $?"
```

```text
paquet interdit : zlib
code : 0
```

We keep a report with `tee`, but the code shown is `0`: it is `tee`'s, not the gate's. The refusal is lost.

```bash
bash -c 'set -o pipefail; bash barriere.sh | tee rapport.txt'
echo "code : $?"
```

```text
paquet interdit : zlib
code : 1
```

With `set -o pipefail`, the pipe returns the code of the first failing command: `1`.

## ⏳ 5. A report that is too old

```bash
touch -d '2 days ago' vieux.txt
find vieux.txt rapport.txt -mmin +1440
```

```text
vieux.txt
```

`find -mmin +1440` keeps only files older than 1440 minutes, that is 24 hours. Only `vieux.txt` is shown: a report of that age is no longer valid proof.

## 🧹 Clean up

```bash
docker rm -f essai-lecture essai-lecture2
docker rmi essai-sans
cd
rm -r essai-preuve
```

The containers, the image and the practice folder are gone.

## 🎯 The challenge

Your turn: scan two provided images, keep the reports untouched, and write a gate that refuses one and accepts the other.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge image-scan-de-vulnerabilites
```

Connect again to work:

```bash
dsoxlab run image-scan-de-vulnerabilites
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check image-scan-de-vulnerabilites
```
