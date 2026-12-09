# Drive another engine with a context

A **context** tells the `docker` command which engine to talk to: the local one, or another through SSH.

Related page: [Administer the Docker daemon and its contexts](https://www.stephane-robert.info/en/docs/docker/administer-the-docker-daemon-and-its-contexts/).

## 🔧 Before you start

```bash
dsoxlab run docker-contexte-ssh
```

The lab prepares an SSH access named `dsoxlab-ssh-target` to a second machine. It belongs to the challenge.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📋 1. List the contexts

```bash
docker context ls
```

```text
NAME        DESCRIPTION                               DOCKER ENDPOINT               ERROR
default *   Current DOCKER_HOST based configuration   unix:///var/run/docker.sock
```

The star marks the context in use.

## ➕ 2. Create one

```bash
docker context create essai-local --docker host=unix:///run/docker.sock
docker context create essai-loin --docker host=ssh://essai-inconnu
docker context ls
```

```text
essai-local
Successfully created context "essai-local"
essai-loin
Successfully created context "essai-loin"
NAME          DESCRIPTION                               DOCKER ENDPOINT               ERROR
default *     Current DOCKER_HOST based configuration   unix:///var/run/docker.sock
essai-local                                             unix:///run/docker.sock
essai-loin                                              ssh://essai-inconnu
```

`unix://` targets a local engine, `ssh://name` a remote one. `name` can be an alias from `~/.ssh/config`. Creating a context tests nothing.

## 🎯 3. Use it for one command

```bash
docker --context essai-local ps
docker context show
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
default
```

`--context` does not change the selected context.

## ❌ 4. A context that does not answer

```bash
docker --context essai-loin ps
```

```text
error during connect: Get "http://docker.example.com/v1.56/containers/json": command [ssh -o ConnectTimeout=30 -T -- essai-inconnu docker system dial-stdio] has exited with exit status 255, make sure the URL is valid, and Docker 18.09 or later is installed on the remote host: stderr=ssh: Could not resolve hostname essai-inconnu: Name or service not known
```

The error comes from SSH: test `ssh name` first.

## 🔀 5. Select, then come back

```bash
docker context use essai-local
docker context show
docker context use default
```

```text
essai-local
Current context is now "essai-local"
essai-local
default
Current context is now "default"
```

`use` changes the context for all following commands. Go back to `default` afterwards.

## 🪪 6. Know which engine answers

```bash
docker --context essai-local info
```

```text
 Server Version: 29.9.2
 Name: docker.lab
 ID: 36d65223-a530-4bd0-9da2-556179fb0080
```

`Name` is the name of the machine answering: proof you reach the right engine.

## 🧹 Clean up

```bash
docker context rm essai-local essai-loin
docker context show
```

The practice contexts are gone and `default` is selected.

## 🎯 The challenge

Your turn: drive the engine of the second machine without changing the current context.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-contexte-ssh
```

Connect again to work:

```bash
dsoxlab run docker-contexte-ssh
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-contexte-ssh
```
