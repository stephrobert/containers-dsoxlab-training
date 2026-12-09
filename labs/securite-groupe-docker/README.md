# Remove an account's access to Docker

Whoever can talk to the daemon can become **root** on the machine. That access goes through the `/run/docker.sock` file.

Related page: [Remove direct access to the Docker daemon](https://www.stephane-robert.info/en/docs/docker/remove-direct-access-to-the-docker-daemon/).

## 🔧 Before you start

```bash
dsoxlab run securite-groupe-docker
```

The lab prepares a `dsoxlab-auditor` account. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 👤 1. A practice account in the docker group

```bash
sudo useradd -m essai-un
sudo usermod -aG docker essai-un
id essai-un
```

```text
uid=1002(essai-un) gid=1002(essai-un) groups=1002(essai-un),989(docker)
```

`-aG` **adds** a group. Without the `a`, every other group would be removed.

## ⚠️ 2. What this access allows

```bash
sudo -u essai-un docker run --rm -v /etc:/hote:ro alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a head -n 1 /hote/shadow
```

```text
root:*:20787:0:99999:7:::
```

With no `sudo` of its own, this account reads the machine password file.

## ➖ 3. Remove the group

```bash
sudo gpasswd -d essai-un docker
sudo -u essai-un docker ps
```

```text
Removing user essai-un from group docker
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

`gpasswd -d` removes a single group. A session already open keeps its old rights until logout.

## 🚪 4. Another door: the ACL

```bash
sudo setfacl -m u:essai-un:rw /run/docker.sock
sudo -u essai-un docker ps
getfacl /run/docker.sock
```

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
getfacl: Removing leading '/' from absolute path names
# file: run/docker.sock
# owner: root
# group: docker
user::rw-
user:essai-un:rw-
group::rw-
mask::rw-
other::---
```

An **ACL** is a right given to one account on a file. The account left the group, yet still gets in.

## 🔒 5. Close that door too

```bash
sudo setfacl -x u:essai-un /run/docker.sock
sudo -u essai-un docker ps
```

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

## 🧹 Clean up

```bash
sudo userdel -r essai-un
ls -l /run/docker.sock
```

The practice account is gone.

## 🎯 The challenge

Your turn: an account whose job is done can still reach the daemon.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-groupe-docker
```

Connect again to work:

```bash
dsoxlab run securite-groupe-docker
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-groupe-docker
```
