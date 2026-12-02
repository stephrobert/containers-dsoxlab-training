# Let the SSH agent sign a clone during the build

The lesson shows how to clone a private Git repository during a build without
giving the private key to the build. An SSH agent keeps the key on the
machine, BuildKit hands its socket to a single step with `--mount=type=ssh`,
and `git` gets its connection signed there. This course makes you load a key
into an agent, see the socket in the step that mounts it, check a server's key
before trusting it, then prove that no key enters the image.

You work in `~/essai-agent`, with a test Git server named `essai-git`, a key
`cle-essai` and `essai-agent:*` images. The challenge uses another server,
another key and another repository: you will do it on your own, at the end.

Related page: [BuildKit: build secrets and private access](https://www.stephane-robert.info/en/docs/docker/build-with-secrets-and-private-access/).

## 🔧 Before you start

Start the lab:

```bash
dsoxlab run buildkit-cloner-par-l-agent-ssh
```

You are now connected to `docker.lab`, a Debian 13 machine where the Docker
engine runs. Create the working directory, then store the base image and the
machine address in two variables. **Keep the same terminal until the
cleanup**: the variables, and the SSH agent you are about to start, only exist
in it.

```bash
mkdir -p ~/essai-agent/hote ~/essai-agent/contexte && cd ~/essai-agent
ALPINE=alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
HOTE=$(hostname -I | awk '{print $1}')
echo "$HOTE"
```

```text
10.10.120.11
```

`HOTE` is the address of the VM on the lab network. The build will receive it
to reach the Git server, which publishes its port on the VM.

The outputs of this course were recorded on this machine on 2 December
2026, with Docker Engine 29.9.2 and Buildx 0.38.1. The VM address, the key
fingerprints and the image IDs change from one run to the next.

## 🔑 Exercise 1: load a key into an agent, and start a server that accepts only that key

Make a throwaway key, without a passphrase, then start an SSH agent and load
the key into it. `eval` applies to the shell the variables that `ssh-agent`
prints, including `SSH_AUTH_SOCK`, the path of the agent socket:

```bash
ssh-keygen -q -t ed25519 -N '' -C essai-agent -f cle-essai
eval "$(ssh-agent -s)"
ssh-add cle-essai
ssh-add -l
```

```text
Agent pid 4336
Identity added: cle-essai (essai-agent)
256 SHA256:pBHUvj8QtT0qnHM2eZubs/1k20lORTKf1ddBtHokU28 essai-agent (ED25519)
```

`ssh-add -l` lists the key fingerprint, followed by its `essai-agent`
comment. From now on, the agent signs connections on behalf of anyone who
talks to it through the socket, without ever handing out the key.

Now start the test Git server. The `depot-git.sh` script, put in place by the
lab, installs OpenSSH and Git in an Alpine container, authorises only the
`hote/autorisee.pub` public key, and creates the `bibliotheque` repository with
a `version.txt` file. The loop waits at most 30 seconds for the server to
answer:

```bash
cp cle-essai.pub hote/autorisee.pub
docker run -d --quiet --name essai-git \
  -e PORT=2297 -e DEPOT=bibliotheque -e FICHIER=version.txt -e CONTENU=bibliotheque-2.4 \
  -p 2297:2297 -v ~/essai-agent/hote:/hote:ro \
  -v /opt/lab-buildkit-agent/depot-git.sh:/depot-git.sh:ro \
  "$ALPINE" sh /depot-git.sh > /dev/null
for i in $(seq 1 30); do ssh-keyscan -p 2297 -t ed25519 "$HOTE" 2>/dev/null | grep -q ssh-ed25519 && break; sleep 1; done
docker logs essai-git 2>&1 | grep 'Server listening'
```

```text
Server listening on 0.0.0.0 port 2297.
Server listening on :: port 2297.
```

The server log says that `sshd` listens on port 2297.

## 🔌 Exercise 2: the agent socket only exists in the step that mounts it

Write a Dockerfile where one step mounts the agent and asks it for its keys,
and where the next step, without a mount, looks for the socket. Build it with
`--ssh default`, which hands the build the agent your `SSH_AUTH_SOCK` points
to:

```bash
cat > Dockerfile.socket <<EOF
FROM $ALPINE
RUN apk add --no-cache openssh-client
RUN --mount=type=ssh ssh-add -l
RUN echo "socket=\${SSH_AUTH_SOCK:-absente}"
EOF
docker build --no-cache --progress=plain --ssh default \
  -f Dockerfile.socket -t essai-agent:socket . 2>&1 | grep -E '\(ED25519\)$|[0-9] socket='
```

```text
#6 0.243 256 SHA256:pBHUvj8QtT0qnHM2eZubs/1k20lORTKf1ddBtHokU28 essai-agent (ED25519)
#7 0.193 socket=absente
```

The first line comes from the step that mounts the agent: it sees the
`essai-agent` key, which you loaded on the VM. The second comes from the next
step: for it, the socket does not exist (`absente`). BuildKit lends the agent
to a single instruction, and the key itself never leaves the VM.

## 🔍 Exercise 3: check the server key before trusting it

Write in `contexte/` a Dockerfile that clones the `bibliotheque` repository.
It copies a `known_hosts` file, where SSH looks for the public key of the
servers it knows. Start with an empty file:

```bash
cat > contexte/Dockerfile <<'EOF'
# syntax=docker/dockerfile:1@sha256:4edf897a3ffa55b89f906fc8cc78afdb3f1834cc9c7083565e611a8a7d5fe99e
ARG ALPINE
FROM ${ALPINE}
ARG DEPOT_HOTE
RUN apk add --no-cache git openssh-client
COPY known_hosts /root/.ssh/known_hosts
RUN --mount=type=ssh,required=true \
    git clone ssh://git@${DEPOT_HOTE}:2297/srv/git/bibliotheque.git /bibliotheque
CMD ["cat", "/bibliotheque/version.txt"]
EOF
: > contexte/known_hosts
docker build --progress=plain --ssh default --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:clone contexte 2>&1 | grep -E '^#[0-9]+ [0-9.]+ (Host key|fatal)'
```

```text
#10 0.198 Host key verification failed.
#10 0.198 fatal: Could not read from remote repository.
```

The agent was handed over, but SSH refuses to connect to a server it does not
know. This is on purpose: without this check, any machine pretending to be the
server would receive your connection.

Read the key the server presents, then compare its fingerprint with the one of
the key the server really holds. `ssh-keygen -lf` prints the fingerprint of a
key or of a `known_hosts` line:

```bash
ssh-keyscan -p 2297 -t ed25519 "$HOTE" 2>/dev/null > contexte/known_hosts
ssh-keygen -lf contexte/known_hosts
docker exec essai-git ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```text
256 SHA256:AUYmA0KIxxwUwU7zvPA8SA7VTS9y6D4XB1VMlX6Lhws [10.10.120.11]:2297 (ED25519)
256 SHA256:AUYmA0KIxxwUwU7zvPA8SA7VTS9y6D4XB1VMlX6Lhws root@c9846dabadf1 (ED25519)
```

Both `SHA256:` fingerprints are identical: the line read by `ssh-keyscan` is
indeed the server's. With a real hosting service, the second fingerprint comes
from its documentation, and that one is the reference. Rebuild:

```bash
docker build -q --ssh default --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:clone contexte > /dev/null
docker run --rm essai-agent:clone
```

```text
bibliotheque-2.4
```

The clone succeeded, signed by the agent, and the image prints the content of
`version.txt`.

## 🧪 Exercise 4: prove that no key entered the image

An OpenSSH private key is base64-encoded text. Take a line from the middle of
`cle-essai`: it is unique to this key, and no binary of the image contains it.
Export the image, then look for this line in every blob, decompressed with
`zcat -f` as in the lesson:

```bash
LIGNE=$(sed -n 3p cle-essai)
docker save essai-agent:clone -o clone.tar
mkdir -p ex && tar -xf clone.tar -C ex
total=0
for f in ex/blobs/sha256/*; do
  n=$(zcat -f "$f" 2>/dev/null | grep -a -c -F -- "$LIGNE")
  total=$((total + n))
done
echo "blobs=$(ls ex/blobs/sha256 | wc -l) occurrences=$total"
docker history --no-trunc essai-agent:clone | grep -c 'essai-agent'
docker image inspect essai-agent:clone --format '{{json .Config.Env}}'
```

```text
blobs=10 occurrences=0
0
["PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"]
```

No occurrence of the key in the blobs, no trace of the `essai-agent` comment
in the history, and no `SSH_AUTH_SOCK` in the image environment. The
`/root/.ssh/known_hosts` file is in a layer, but it only holds the server's
public key, which is not a secret.

## 🚫 Exercise 5: require the agent, and see what the cache hides

The mount of exercise 3 carries `required=true`. Build without `--ssh`, and
without cache so that the step really runs:

```bash
docker build --no-cache --progress=plain --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:sans contexte 2>&1 | grep ERROR
```

```text
#10 ERROR: unset ssh forward key default
ERROR: failed to build: failed to solve: unset ssh forward key default
```

BuildKit refuses to run the step and names what is missing: the `default`
agent key. Without `required=true`, the step would have started, and the
failure would have come later, from `git`, with a message that does not
mention the agent.

Now run the same command again, without `--no-cache`:

```bash
docker build --progress=plain --build-arg ALPINE="$ALPINE" \
  --build-arg DEPOT_HOTE="$HOTE" -t essai-agent:sans contexte 2>&1 | grep -E 'CACHED|ERROR' | tail -2
```

```text
#9 CACHED
#10 CACHED
```

The build succeeds without an agent: the clone step comes out `CACHED`, from
the successful build of exercise 3, and `required=true` is not checked on a
step that does not run. A build that must prove it depends on the agent is
therefore run with `--no-cache`.

## 🧹 Cleanup

Stop the agent, remove the test server and the images, then delete the files
one by one: `rmdir` refuses a directory that is not empty, which warns you if
a file escaped the cleanup. `ssh-agent -k` prints `unset` commands that only
`eval` applies.

```bash
eval "$(ssh-agent -k)"
docker rm -f essai-git
docker image rm essai-agent:socket essai-agent:clone essai-agent:sans
cd ~/essai-agent
rm -f ex/blobs/sha256/* ex/index.json ex/manifest.json ex/oci-layout
rmdir ex/blobs/sha256 ex/blobs ex
rm -f contexte/Dockerfile contexte/known_hosts hote/autorisee.pub
rmdir contexte hote
rm -f cle-essai cle-essai.pub Dockerfile.socket clone.tar
cd ~ && rmdir ~/essai-agent
```

```text
Agent pid 4336 killed
essai-git
Untagged: essai-agent:socket
Deleted: sha256:5485b031d8c6f2d13a1738deef372ed6c3e1df4482dcf10296460ab40fca0698
Untagged: essai-agent:clone
Deleted: sha256:11ce42b07dcbf08b6155eb7dfdada7c7c0802d88288cce85207d4c20ffdea8f7
Untagged: essai-agent:sans
Deleted: sha256:d6ec86cfb5758f42fd0c9a17618633e7358717a559f8663a04066696bff348f4
```

Go back to your workstation, then check that the lab is back to its starting
state:

```bash
exit
dsoxlab check
```

The score is 0: you have not touched the challenge yet.

## 🎯 The challenge

Read the brief in [challenge/README.md](challenge/README.md), then do it on
your own, without going back to the commands of this course.
