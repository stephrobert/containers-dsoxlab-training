# A container that restarts forever

The restart policy starts a failing container again. It makes the fault visible, it does not cause it.

Related page: [Read a Docker startup failure: exit codes and loops](https://www.stephane-robert.info/en/docs/docker/read-a-startup-failure/).

## 🔧 Before you start

```bash
dsoxlab run troubleshoot-boucle-de-redemarrage
```

The lab prepares `appli-plafond`, `appli-sans-fin` and `appli-saine`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔁 1. Create a loop

```bash
docker run -d --name essai-boucle --restart always alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo reglage manquant; exit 1'
sleep 10
docker ps -a --filter name=essai-boucle
```

```text
851ef2f019f2...
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                         PORTS     NAMES
851ef2f019f2   alpine:3.24.3   "sh -c 'echo reglage…"   10 seconds ago   Restarting (1) 2 seconds ago             essai-boucle
```

`--restart always` restarts after every exit. The state shows `Restarting`, with the last code in brackets.

## 📜 2. Read the logs

```bash
docker logs essai-boucle
```

```text
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
reglage manquant
```

The message comes back at every attempt. It tells you what to fix.

## 🔢 3. Count the attempts

```bash
docker inspect essai-boucle
```

```text
        "Name": "/essai-boucle",
        "RestartCount": 7,
                "Name": "always",
                "MaximumRetryCount": 0
                    "Name": "overlayfs"
```

`RestartCount` counts restarts, `Name` under `RestartPolicy` gives the policy.

## 🛑 4. Set a ceiling

```bash
docker run -d --name essai-plafond --restart on-failure:3 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo reglage manquant; exit 1'
sleep 10
docker ps -a --filter name=essai-plafond
docker inspect essai-plafond
```

```text
CONTAINER ID   IMAGE           COMMAND                  CREATED          STATUS                     PORTS     NAMES
233300ea94b8   alpine:3.24.3   "sh -c 'echo reglage…"   11 seconds ago   Exited (1) 8 seconds ago             essai-plafond
        "Name": "/essai-plafond",
        "RestartCount": 3,
                "MaximumRetryCount": 3
```

After three restarts Docker gives up: the state stays `Exited` and `RestartCount` stops moving.

## 🩺 5. Fix the cause

```bash
docker rm -f essai-boucle
docker run -d --name essai-boucle --restart always -e REGLAGE=ok alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'test -n "$REGLAGE" || exit 1; sleep 600'
sleep 3
docker ps --filter name=essai-boucle
```

```text
essai-boucle
c7335c29689f...
CONTAINER ID   IMAGE           COMMAND                   CREATED         STATUS         PORTS     NAMES
c7335c29689f   alpine:3.24.3   "sh -c 'test -n \"$RE…"   3 seconds ago   Up 3 seconds             essai-boucle
```

Once the setting is provided, the container stays up. The policy did not change.

## ✏️ 6. Change the policy without recreating

```bash
docker update --restart no essai-boucle
docker inspect essai-boucle
```

```text
essai-boucle
                "Name": "no",
```

`docker update` changes an existing container.

## 🧹 Clean up

```bash
docker rm -f essai-boucle essai-plafond
```

The practice containers are gone.

## 🎯 The challenge

Your turn: one fault, three behaviours.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge troubleshoot-boucle-de-redemarrage
```

Connect again to work:

```bash
dsoxlab run troubleshoot-boucle-de-redemarrage
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check troubleshoot-boucle-de-redemarrage
```
