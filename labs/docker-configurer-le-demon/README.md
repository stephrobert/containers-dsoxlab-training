# Configure the Docker daemon

The **daemon** is the program managing containers. Its settings are in `/etc/docker/daemon.json` and apply to the whole machine.

Related page: [Administer the Docker daemon and its contexts](https://www.stephane-robert.info/en/docs/docker/administer-the-docker-daemon-and-its-contexts/).

## 🔧 Before you start

```bash
dsoxlab run docker-configurer-le-demon
```

The lab prepares its objects on `docker.lab`. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 💾 1. Keep a copy

```bash
mkdir essai-demon
cd essai-demon
```

Everything happens in a practice folder.

```bash
ls /etc/docker
sudo cp /etc/docker/daemon.json . 2>/dev/null; ls
```

```text
certs.d
```

Before any change, copy the file if it exists. **If it already has settings, keep them**: add, do not replace.

## ✍️ 2. Check a file before installing it

Here is a file with a mistake: the extra comma.

```bash
nano essai.json
```

```json
{
  "log-driver": "json-file",
}
```

```bash
sudo dockerd --validate --config-file essai.json
```

```text
unable to configure the Docker daemon with file essai.json: invalid JSON: invalid character '}' looking for beginning of object key string
```

`--validate` reads the file without touching the daemon.

## 📜 3. Write correct settings

Each log file will be 5 MB at most, four are kept. Values are strings, in quotes.

```bash
nano essai.json
```

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "5m",
    "max-file": "4"
  }
}
```

```bash
sudo dockerd --validate --config-file essai.json
```

```text
configuration OK
```

## 🔁 4. Install and restart

```bash
sudo cp essai.json /etc/docker/daemon.json
sudo systemctl reset-failed docker
sudo systemctl restart docker
systemctl is-active docker
```

```text
active
```

Log settings are only read at restart. After several restarts in a row systemd refuses to start Docker again: `reset-failed` resets its counter.

## 🔎 5. New containers get them

```bash
docker run -d --name essai-journal alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sleep 600
docker inspect essai-journal
```

```text
                "Type": "json-file",
                    "max-file": "4",
                    "max-size": "5m"
```

An existing container keeps its old settings: it must be recreated.

## 🧹 Clean up

```bash
docker rm -f essai-journal
if [ -f ~/essai-demon/daemon.json ]; then sudo cp ~/essai-demon/daemon.json /etc/docker/; else sudo rm /etc/docker/daemon.json; fi
sudo systemctl reset-failed docker
sudo systemctl restart docker
cd
rm -rf essai-demon
```

The original settings are back, the practice container and folder are gone.

## 🎯 The challenge

Your turn: every new container must have a bounded log, with no option at start.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-configurer-le-demon
```

Connect again to work:

```bash
dsoxlab run docker-configurer-le-demon
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-configurer-le-demon
```
