# Clone a private repository without giving your key to the image

An **SSH agent** keeps your key in memory and signs for you. The build can ask it to sign without ever seeing the key.

Related page: [BuildKit: build secrets and private access](https://www.stephane-robert.info/en/docs/docker/build-with-secrets-and-private-access/).

## 🔧 Before you start

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

The lab prepares a Git server and a key in `/opt/lab-buildkit-agent`. They belong to the challenge: **do not touch them during the course**. The course starts its own server, on port `2297`.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔐 1. A key and an agent

```bash
mkdir essai-agent
cd essai-agent
```

Everything happens in a practice folder.

```bash
ssh-keygen -t ed25519 -N '' -f cle-essai -q
eval "$(ssh-agent -s)"
ssh-add cle-essai
```

```text
Agent pid 7126
Identity added: cle-essai (ansible@docker.lab)
```

`-N ''` creates a key without passphrase, for practice only. `eval` starts the agent and lets this terminal talk to it. `ssh-add` hands it the key. Keep this terminal until the end.

## 🖥️ 2. Start a practice Git server

```bash
mkdir serveur contexte
cp cle-essai.pub serveur/autorisee.pub
```

```bash
HOTE=$(hostname -I | cut -d' ' -f1)
echo $HOTE
```

`HOTE` keeps the machine address.

```bash
docker run -d --name essai-git -p 2297:2297 \
  -e PORT=2297 -e DEPOT=bibliotheque -e FICHIER=version.txt -e CONTENU=bibliotheque-2.4 \
  -v ~/essai-agent/serveur:/hote:ro \
  -v /opt/lab-buildkit-agent/depot-git.sh:/depot-git.sh:ro \
  alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh /depot-git.sh
```

The `depot-git.sh` script, provided by the lab, creates a repository that only accepts your key. `-e` passes its settings.

```bash
sleep 15
docker logs essai-git
```

```text
Server listening on 0.0.0.0 port 2297.
```

## 🧪 3. The build must know the server

`--mount=type=ssh` lends the agent to this `RUN` only. `required=true` makes the build fail if you forget to lend it.

```bash
nano contexte/Dockerfile
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
ARG DEPOT_HOTE
RUN apk add --no-cache git openssh-client
COPY known_hosts /root/.ssh/known_hosts
RUN --mount=type=ssh,required=true \
    git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque
CMD cat /bibliotheque/version.txt
```

```bash
touch contexte/known_hosts
docker build --progress=plain --ssh default --build-arg DEPOT_HOTE=$HOTE -t essai-agent:1 contexte
```

```text
#8 0.201 Host key verification failed.
#8 0.201 fatal: Could not read from remote repository.
#8 ERROR: process "/bin/sh -c git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque" did not complete successfully: exit code: 128
0.201 Host key verification failed.
0.201 fatal: Could not read from remote repository.
ERROR: failed to build: failed to solve: process "/bin/sh -c git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque" did not complete successfully: exit code: 128
```

Failure: `known_hosts` is empty, the build rejects an unknown server.

## 🪪 4. Record the server after checking it

```bash
ssh-keyscan -p 2297 -t ed25519 $HOTE > contexte/known_hosts
ssh-keygen -lf contexte/known_hosts
docker exec essai-git ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```text
256 SHA256:Cxw/79mJFgcGQf92ziCQnfQCwGIFPvX1zGFrSIICIzE [10.10.120.11]:2297 (ED25519)
256 SHA256:Cxw/79mJFgcGQf92ziCQnfQCwGIFPvX1zGFrSIICIzE root@85c30e1c90e1 (ED25519)
```

`ssh-keyscan` reads the server public key. The two `SHA256:` fingerprints must match: the second one is read directly on the server.

## 📥 5. Clone

```bash
docker build -q --ssh default --build-arg DEPOT_HOTE=$HOTE -t essai-agent:1 contexte
docker run --rm essai-agent:1
```

```text
sha256:b67d95915f73...
bibliotheque-2.4
```

`--ssh default` lends your agent to the build.

## 🔎 6. Check the key is not in the image

```bash
docker run --rm essai-agent:1 ls -a /root/.ssh
```

```text
.
..
known_hosts
```

Only `known_hosts` is there. No private key.

## 🚪 7. Forget --ssh

```bash
docker build --progress=plain --no-cache --build-arg DEPOT_HOTE=$HOTE -t essai-agent:2 contexte
```

```text
ERROR: failed to build: failed to solve: unset ssh forward key default
```

BuildKit refuses before cloning. `--no-cache` is needed here: otherwise it would reuse the previous result.

## 🧹 Clean up

```bash
eval "$(ssh-agent -k)"
docker rm -f essai-git
docker rmi essai-agent:1
cd
rm -rf essai-agent
```

The agent is stopped, the practice server, image and folder are gone.

## 🎯 The challenge

Your turn: an image works, but one of its layers contains the private key.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge buildkit-cloner-par-l-agent-ssh
```

Connect again to work:

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check buildkit-cloner-par-l-agent-ssh
```
