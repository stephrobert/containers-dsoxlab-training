# A port already in use

Two containers cannot publish the same port. The one holding it is not always a container.

Related page: [Publish a Docker port without exposing the whole host](https://www.stephane-robert.info/en/docs/docker/publish-a-port/).

## 🔧 Before you start

```bash
dsoxlab run troubleshoot-conflit-de-port
```

The lab prepares containers and holds ports 18200 and 18201. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 💢 1. Trigger the conflict

```bash
docker run -d --name essai-premier -p 8401:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker run -d --name essai-second -p 8401:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
fb571e8df39f...
20e3efe1c541...
docker: Error response from daemon: failed to set up container networking: driver failed programming external connectivity on endpoint essai-second (5623f5a4a108...): Bind for 0.0.0.0:8401 failed: port is already allocated

Run 'docker run --help' for more information
```

`port is already allocated`: Docker has already given this port to a container.

## 👻 2. The refused container still exists

```bash
docker ps -a --filter name=essai-
```

```text
CONTAINER ID   IMAGE          COMMAND                  CREATED                  STATUS                  PORTS                                     NAMES
20e3efe1c541   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Created                                                           essai-second
fb571e8df39f   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Up Less than a second   0.0.0.0:8401->80/tcp, [::]:8401->80/tcp   essai-premier
```

`essai-second` is in the `Created` state. It holds its name.

```bash
docker run -d --name essai-second -p 8402:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
docker: Error response from daemon: Conflict. The container name "/essai-second" is already in use by container "20e3efe1c541...". You have to remove (or rename) that container to be able to reuse that name.

Run 'docker run --help' for more information
```

Running again with the same name gives another error: remove it first.

## 🕵️ 3. Find the container holding the port

```bash
docker rm essai-second
docker ps --filter publish=8401
```

```text
essai-second
CONTAINER ID   IMAGE          COMMAND                  CREATED                  STATUS                  PORTS                                     NAMES
fb571e8df39f   nginx:1.30.5   "/docker-entrypoint.…"   Less than a second ago   Up Less than a second   0.0.0.0:8401->80/tcp, [::]:8401->80/tcp   essai-premier
```

`--filter publish=` answers directly.

## 🖥️ 4. When it is not a container

```bash
python3 -m http.server 8403 > /dev/null 2>&1 &
sleep 1
docker run -d --name essai-second -p 8403:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
```

```text
a7647905376a...
docker: Error response from daemon: failed to set up container networking: driver failed programming external connectivity on endpoint essai-second (dbebecef9aaa...): failed to bind host port 0.0.0.0:8403/tcp: address already in use

Run 'docker run --help' for more information
```

A program on the machine already listens on 8403. The message changes: `address already in use`.

```bash
docker ps --filter publish=8403
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

The list is empty: no container is involved.

```bash
sudo ss -ltnp 'sport = :8403'
```

```text
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      5            0.0.0.0:8403      0.0.0.0:*    users:(("python3",pid=12336,fd=3))
```

`ss` lists listening ports. The last column names the program and its PID.

## ✅ 5. Free it or pick another port

```bash
kill %1
docker rm essai-second
docker run -d --name essai-second -p 8403:80 nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
docker port essai-second
```

```text
essai-second
56ea80bdadec...
80/tcp -> 0.0.0.0:8403
80/tcp -> [::]:8403
```

Stop the program, or publish elsewhere.

## 🧹 Clean up

```bash
docker rm -f essai-premier essai-second
```

The practice containers are gone.

## 🎯 The challenge

Your turn: two ports are taken, by two different owners.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge troubleshoot-conflit-de-port
```

Connect again to work:

```bash
dsoxlab run troubleshoot-conflit-de-port
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check troubleshoot-conflit-de-port
```
