# Hand over a secret without leaving it around

A password passed with `-e` shows up in `docker inspect`. Mounted as a **read-only file** it stays out of the container configuration.

Related page: [Keep a secret out of the environment](https://www.stephane-robert.info/en/docs/docker/keep-a-secret-out-of-the-environment/).

## 🔧 Before you start

```bash
dsoxlab run secrets-au-runtime
```

The lab prepares a service in `/opt/dsoxlab-secrets-au-runtime`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔑 1. A fake secret

```bash
mkdir essai-jeton
cd essai-jeton
```

Everything happens in a practice folder.

```bash
echo jeton-d-essai-4711 > jeton
chmod 600 jeton
ls -l jeton
```

```text
-rw------- 1 ansible ansible 19 Dec  9 04:52 jeton
```

`600`: readable and writable by you alone.

## 🙈 2. The wrong way: a variable

```bash
docker run -d --name essai-var -e JETON=jeton-d-essai-4711 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-var
```

```text
                "JETON=jeton-d-essai-4711",
```

The secret is visible to anyone who can run `docker inspect`.

## 📎 3. The right way: a mounted file

```bash
docker run -d --name essai-fichier -v ~/essai-jeton/jeton:/run/secrets/jeton:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker exec essai-fichier cat /run/secrets/jeton
```

```text
50208e3b1011...
jeton-d-essai-4711
```

`:ro`: read-only. The program reads the file at start.

## ✋ 4. It cannot change it

```bash
docker exec essai-fichier sh -c 'echo autre > /run/secrets/jeton'
cat jeton
```

```text
sh: can't create /run/secrets/jeton: Read-only file system
jeton-d-essai-4711
```

Write refused, and the source file did not change.

## 🔍 5. It is not in the configuration

```bash
docker inspect essai-fichier | grep -c jeton-d-essai-4711
docker logs essai-fichier | grep -c jeton-d-essai-4711
```

```text
0
0
```

`0` everywhere: the file path appears, never its value.

## 🧮 6. Only publish its fingerprint

```bash
docker exec essai-fichier sha256sum /run/secrets/jeton
```

```text
337918c6fdb6...  /run/secrets/jeton
```

A fingerprint proves the program read the secret without revealing it.

## 🧹 Clean up

```bash
docker rm -f essai-var essai-fichier
cd
rm -r essai-jeton
```

The practice containers and folder are gone.

## 🎯 The challenge

Your turn: a service waits for its token in a file, without it showing up anywhere else.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge secrets-au-runtime
```

Connect again to work:

```bash
dsoxlab run secrets-au-runtime
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check secrets-au-runtime
```
