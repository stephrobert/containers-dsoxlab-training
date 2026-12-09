# Forbid gaining privileges

Some programs carry the **setuid** bit: they run with the powers of their owner, often root. `no-new-privileges` cuts that mechanism inside the container.

Related page: [Harden the runtime: capabilities and privileges](https://www.stephane-robert.info/en/docs/devsecops/containers-iac/docker-security/).

## 🔧 Before you start

```bash
dsoxlab run securite-no-new-privileges
```

The lab prepares a service in `/opt/dsoxlab-securite-no-new-privileges`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧪 1. Build a setuid program

```bash
mkdir essai-gain
cd essai-gain
```

Everything happens in a practice folder.

We copy a small program and give it mode `4755`: the `4` is the setuid bit.

```bash
nano Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN cp /usr/bin/iconv /usr/local/bin/lit && chmod 4755 /usr/local/bin/lit
```

```bash
docker build -q -t essai-gain .
```

```text
sha256:43966080226bd9a2719b5261d655c95180963946d25a128584fb52dd4ade5fee
```

## 👤 2. Run it as non-root

```bash
docker run --rm --user 1000:1000 essai-gain cat /etc/shadow
docker run --rm --user 1000:1000 essai-gain lit /etc/shadow
```

```text
cat: can't open '/etc/shadow': Permission denied
root:*::0:::::
bin:!::0:::::
daemon:!::0:::::
lp:!::0:::::
sync:!::0:::::
shutdown:!::0:::::
halt:!::0:::::
mail:!::0:::::
news:!::0:::::
uucp:!::0:::::
cron:!::0:::::
ftp:!::0:::::
sshd:!::0:::::
games:!::0:::::
ntp:!::0:::::
guest:!::0:::::
nobody:!::0:::::
```

`cat` is denied: user 1000 cannot read this file. But `lit`, a copy of `iconv` with the setuid bit, reads it with root rights.

## 🛑 3. With the barrier

```bash
docker run --rm --user 1000:1000 --security-opt no-new-privileges essai-gain lit /etc/shadow
```

```text
iconv: /etc/shadow: Permission denied
```

Denied: the setuid bit has no effect.

## 🔬 4. See it in the process

```bash
docker run --rm --security-opt no-new-privileges essai-gain grep NoNewPrivs /proc/1/status
```

```text
NoNewPrivs:	1
```

`1`: the barrier is on.

## 📝 5. In a Compose file

`security_opt` accepts `no-new-privileges:true`.

```bash
nano compose.yaml
```

```yaml
services:
  worker:
    image: essai-gain
    user: "1000:1000"
    command: sleep 600
    security_opt:
      - no-new-privileges:true
```

```bash
docker compose up -d
sleep 1
docker compose exec worker lit /etc/shadow
```

```text
iconv: /etc/shadow: Permission denied
```

## 🧹 Clean up

```bash
docker compose down
cd
rm -r essai-gain
docker rmi essai-gain
```

The practice stack, image and folder are gone.

## 🎯 The challenge

Your turn: a setuid program gives root to a service that does not need it.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-no-new-privileges
```

Connect again to work:

```bash
dsoxlab run securite-no-new-privileges
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-no-new-privileges
```
