# Upgrade Docker without stopping containers

Upgrading the engine restarts the daemon. With **live-restore**, containers keep running meanwhile.

Related page: [Upgrade Docker Engine and back up its configuration](https://www.stephane-robert.info/en/docs/docker/upgrade-docker-engine-without-stopping-containers/).

## 🔧 Before you start

```bash
dsoxlab run docker-mettre-a-jour-le-moteur
```

The lab prepares an older engine and a running service. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🔭 1. See the versions

```bash
docker version
```

```text
Client: Docker Engine - Community
 Version:           29.9.2
Server: Docker Engine - Community
  Version:          29.9.2
  Version:          v2.4.2
  Version:          1.5.2
  Version:          0.19.0
```

```bash
apt-cache madison docker-ce | head -n 3
```

```text
 docker-ce | 5:29.10.1-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
 docker-ce | 5:29.10.0-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
 docker-ce | 5:29.9.3-1~debian.13~trixie | https://download.docker.com/linux/debian trixie/stable amd64 Packages
```

The second column is the exact version name `apt` expects. Newest first: not necessarily the one you want.

## 📌 2. Hold the packages

```bash
sudo apt-mark hold curl
apt-mark showhold
sudo apt-mark unhold curl
```

```text
curl set on hold.
containerd.io
curl
docker-buildx-plugin
docker-ce
docker-ce-cli
docker-ce-rootless-extras
docker-compose-plugin
Canceled hold on curl.
```

`hold` prevents a package upgrade, `unhold` lifts it. We practise on `curl` to leave the Docker packages alone.

## 🧪 3. Simulate before acting

```bash
apt-get -s install docker-ce
```

```text
The following held packages will be changed:
The following packages will be upgraded:
1 upgraded, 0 newly installed, 0 to remove and 5 not upgraded.
Inst docker-ce [5:29.9.2-1~debian.13~trixie] (5:29.10.1-1~debian.13~trixie Docker CE:trixie [amd64])
```

`-s` simulates: nothing is installed. A held package is reported. For a precise version write `docker-ce=EXACT_NAME`, same for `docker-ce-cli`, after `unhold`.

## 💾 4. Back up the configuration

```bash
mkdir essai-demon
cd essai-demon
```

Everything happens in a practice folder.

```bash
sudo cp /etc/docker/daemon.json . 2>/dev/null; ls
```

## 🛟 5. Enable live-restore

If your `daemon.json` already has settings, **add** the line without removing the others.

```bash
nano essai.json
```

```json
{
  "live-restore": true
}
```

```bash
sudo cp essai.json /etc/docker/daemon.json
sudo systemctl reload docker
sleep 2
docker info
```

```text
 Live Restore Enabled: true
```

`reload` reads this setting without restarting.

## 💓 6. Prove the container survives

```bash
docker run -d --name essai-temoin alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
sleep 5
sudo systemctl reset-failed docker
sudo systemctl restart docker
sleep 3
docker ps --filter name=essai-temoin
```

```text
2c9c57cd2ce1...
CONTAINER ID   IMAGE           COMMAND       CREATED         STATUS         PORTS     NAMES
2c9c57cd2ce1   alpine:3.24.3   "sleep 600"   9 seconds ago   Up 9 seconds             essai-temoin
```

`STATUS` still counts from the first start: the container was never stopped.

## 🧹 Clean up

```bash
docker rm -f essai-temoin
if [ -f daemon.json ]; then sudo cp daemon.json /etc/docker/; else sudo rm /etc/docker/daemon.json; fi
sudo systemctl reload docker
cd
rm -rf essai-demon
```

The original configuration is back, the practice container and folder are gone.

## 🎯 The challenge

Your turn: move the engine to a precise version without stopping the service.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-mettre-a-jour-le-moteur
```

Connect again to work:

```bash
dsoxlab run docker-mettre-a-jour-le-moteur
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-mettre-a-jour-le-moteur
```
