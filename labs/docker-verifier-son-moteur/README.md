# Docker is installed, but does it work?

Docker has two parts: the **client**, the `docker` command, and the **daemon**, the
program doing the work. This course teaches you which one answers.

Related page (French): [Install Docker and prove it works](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/installation/).

## 🔧 Before you start

```bash
dsoxlab run docker-verifier-son-moteur
```

You are connected to `docker.lab`. On this machine Docker is broken **on purpose**: that is the challenge. During the
course, look but do not fix it.

Outputs come from Docker 29.9.2 on Debian 13, on 8 December 2026. Your IDs, dates
and durations will differ.

## 🔍 1. Does the client answer?

```bash
docker --version
```

```text
Docker version 29.9.2, build a82e528
```

The command is installed. It says nothing about the daemon.

## 📞 2. Does the daemon answer?

```bash
docker version
```

The `Client` block is always printed. Below it, two errors are possible:

```text
Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

The first means nobody answers: look at the **service**. The second means you are not
allowed to talk to it: look at **groups**.

## ⚙️ 3. Read a service state

`systemd` manages services. Two different questions:

```bash
systemctl is-active docker
systemctl is-enabled docker
```

`is-active`: is it running now? `is-enabled`: will it start with the machine? Note both.

## 🔁 4. Start and enable, on another service

Practise on `systemd-timesyncd`, which keeps the machine clock right.

```bash
sudo systemctl stop systemd-timesyncd
systemctl is-active systemd-timesyncd
systemctl is-enabled systemd-timesyncd
```

```text
inactive
enabled
```

Stopped but still enabled. Start it, then disable it:

```bash
sudo systemctl start systemd-timesyncd
sudo systemctl disable systemd-timesyncd
systemctl is-active systemd-timesyncd
systemctl is-enabled systemd-timesyncd
```

```text
Removed '/etc/systemd/system/sysinit.target.wants/systemd-timesyncd.service'.
Removed '/etc/systemd/system/dbus-org.freedesktop.timesync1.service'.
active
disabled
```

It runs but will not come back after a reboot. Put it back:

```bash
sudo systemctl enable systemd-timesyncd
```

## 👥 5. Groups

The daemon listens on a special file, the *socket*. See who may use it:

```bash
ls -l /var/run/docker.sock
```

```text
srw-rw---- 1 root docker 0 Dec  8 19:51 /var/run/docker.sock
```

Only `root` and members of the `docker` group may. `id` lists an account's groups.
Practise with a test account and the `adm` group:

```bash
sudo useradd -m essai
id essai
```

```text
uid=1002(essai) gid=1002(essai) groups=1002(essai)
```

```bash
sudo usermod -aG adm essai
id essai
```

```text
uid=1002(essai) gid=1002(essai) groups=1002(essai),4(adm)
```

`-aG` **adds** a group. Without the `a`, the group list is replaced. A logged-in account
sees its new group only after logging in again.

## ✅ 6. The proof

When the engine is healthy, one command proves it: `docker run hello-world`. It pulls a
tiny image, runs a container and prints `Hello from Docker!`. You will do this in the
challenge, with another image.

## 🧹 Cleanup

```bash
sudo userdel -r essai
```

The `mail spool (/var/mail/essai) not found` message is expected.

## 🎯 The challenge

Your turn: make this engine usable, now and after a reboot, then prove it runs a
container.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge docker-verifier-son-moteur
```

Connect again to work:

```bash
dsoxlab run docker-verifier-son-moteur
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check docker-verifier-son-moteur
```
