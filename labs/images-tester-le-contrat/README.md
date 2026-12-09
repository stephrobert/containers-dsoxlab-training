# Write a test that rejects a broken image

A useful test answers with its **exit code**: `0` to accept, anything else to reject. A test that accepts everything is useless.

Related page: [Test the contract of an image](https://www.stephane-robert.info/en/docs/docker/test-an-image-contract/).

## 🔧 Before you start

```bash
dsoxlab run images-tester-le-contrat
```

The lab prepares the `/opt/dsoxlab-images-tester-le-contrat` folder. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🙈 1. A test that accepts everything

```bash
mkdir essai-tests
cd essai-tests
```

Everything happens in a practice folder.

The `false` command always fails.

```bash
nano test.sh
```

```bash
#!/bin/bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a false
echo "image acceptee"
```

```bash
bash test.sh
echo $?
```

```text
image acceptee
0
```

`$?` is the code of the last command. The script carried on after the failure and returns `0`.

## 🚫 2. Really reject

`||` runs what follows only when the command fails.

```bash
nano test.sh
```

```bash
#!/bin/bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a false || { echo "REFUSE"; exit 1; }
echo "image acceptee"
```

```bash
bash test.sh
echo $?
```

```text
REFUSE
1
```

## 🌐 3. A 500 error taken as success

```bash
docker run -d --init --name essai-web -p 127.0.0.1:8099:8080 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a \
  nc -lk -p 8080 -e printf 'HTTP/1.1 500 Panne\r\nContent-Length: 3\r\n\r\nko\n'
```

This tiny server always answers « error 500 ».

```bash
sleep 1
curl -s http://127.0.0.1:8099
echo $?
```

```text
ko
0
```

```bash
curl -fsS http://127.0.0.1:8099
echo $?
```

```text
curl: (22) The requested URL returned error: 500
22
```

Without `-f`, `curl` returns `0` as soon as it gets an answer. With `-f`, a server error makes the command fail.

## 📣 4. Read the message of an image that refuses to start

```bash
docker run --name essai-dit alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo VARIABLE manquante >&2; exit 1'
echo $?
```

```text
VARIABLE manquante
1
```

```bash
docker logs essai-dit 2>&1 | grep -c manquante
```

```text
1
```

The message went to the error stream. `2>&1` merges it with normal output so `grep` can read it. `-c` counts the matching lines.

## ⏳ 5. Never wait forever

```bash
timeout 3 docker run --rm --init --name essai-long alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
echo $?
```

```text
124
```

`timeout 3` stops the command after three seconds and returns `124`. `--init` is required: without it `sleep` ignores the stop request and the wait goes on.

## 🧹 6. Clean up even when the test fails

`trap ... EXIT` runs the command when the script ends, whatever the reason.

```bash
nano trap.sh
```

```bash
#!/bin/bash
trap 'docker rm -f essai-temoin > /dev/null' EXIT
docker run -d --name essai-temoin alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600 > /dev/null
echo "test en cours"
exit 1
```

```bash
bash trap.sh
docker ps -a --filter name=essai-temoin
```

```text
test en cours
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

No container is left.

## 🧹 Clean up

```bash
docker rm -f essai-web essai-dit essai-long
cd
rm -r essai-tests
```

The practice containers and folder are gone.

## 🎯 The challenge

Your turn: write the script that accepts the good image and rejects the others.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge images-tester-le-contrat
```

Connect again to work:

```bash
dsoxlab run images-tester-le-contrat
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check images-tester-le-contrat
```
