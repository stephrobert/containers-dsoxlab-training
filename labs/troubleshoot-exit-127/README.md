# Read the exit code

When a container does not start and its logs are empty, the exit code and the record say what to look for.

Related page: [Read a Docker startup failure: exit codes and loops](https://www.stephane-robert.info/en/docs/docker/read-a-startup-failure/).

## 🔧 Before you start

```bash
dsoxlab run troubleshoot-exit-127
```

The lab prepares the stopped containers `panne-a`, `panne-b` and `panne-c`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔤 1. A command that does not exist

```bash
docker run --name essai-inconnue alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a slep 5
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "slep": executable file not found in $PATH

Run 'docker run --help' for more information
```

The name is misspelled.

```bash
docker ps -a --filter name=essai-inconnue
docker logs essai-inconnue
```

```text
CONTAINER ID   IMAGE           COMMAND    CREATED                  STATUS    PORTS     NAMES
2353b60c06d3   alpine:3.24.3   "slep 5"   Less than a second ago   Created             essai-inconnue
```

The state is `Created`: the container never started, so it wrote nothing.

## 🗂️ 2. The diagnosis is in the record

```bash
docker inspect essai-inconnue
```

```text
            "ExitCode": 127,
            "Error": "failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: \"slep\": executable file not found in $PATH",
```

The `ExitCode` and `Error` lines give the answer. `127`: command not found.

## 🔒 3. A file that cannot be executed

Create this small script. The first line says which program must read it.

```bash
nano essai-script.sh
```

```sh
#!/bin/sh
echo salut
```

```bash
docker run --name essai-droits -v "$PWD/essai-script.sh:/script.sh" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "/script.sh": permission denied

Run 'docker run --help' for more information
```

The file exists but has no execute permission. The code is then `126`.

```bash
docker inspect essai-droits
```

```text
            "ExitCode": 126,
```

## 🔧 4. Fix it

```bash
chmod +x essai-script.sh
docker run --rm -v "$PWD/essai-script.sh:/script.sh" alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a /script.sh
```

```text
salut
```

`chmod +x` grants the execute permission.

## 📣 5. A command that runs and fails

```bash
docker run --name essai-echec alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a ls /absent
docker ps -a --filter name=essai-echec
docker logs essai-echec
```

```text
ls: /absent: No such file or directory
CONTAINER ID   IMAGE           COMMAND        CREATED                  STATUS                              PORTS     NAMES
6e9791a65efa   alpine:3.24.3   "ls /absent"   Less than a second ago   Exited (1) Less than a second ago             essai-echec
ls: /absent: No such file or directory
```

Here the program started: the state is `Exited` and the logs explain. The code comes from the program itself.

## 🧹 Clean up

```bash
docker rm essai-inconnue essai-droits essai-echec
rm essai-script.sh
```

The practice containers and script are gone.

## 🎯 The challenge

Your turn: three containers failed for three reasons.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge troubleshoot-exit-127
```

Connect again to work:

```bash
dsoxlab run troubleshoot-exit-127
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check troubleshoot-exit-127
```
