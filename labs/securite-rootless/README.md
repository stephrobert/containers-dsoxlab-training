# Run a service under an account without root

In **rootless** mode the Docker daemon runs under an ordinary account, as a service of that account. Here you learn to drive such a service.

Related page: [Run Docker in rootless mode](https://www.stephane-robert.info/en/docs/docker/run-docker-in-rootless-mode/).

## 🔧 Before you start

```bash
dsoxlab run securite-rootless
```

The lab prepares a `dsoxlab-rootless` account and its service. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 👤 1. An account and its lingering session

```bash
sudo useradd -m -s /bin/bash essai-r
sudo loginctl enable-linger essai-r
id -u essai-r
```

```text
1002
```

`enable-linger` lets the account services run without a login. The number shown is its UID.

## 📝 2. A service of its own

A service that only waits. The usual folder is `~/.config/systemd/user/` of the account.

```bash
nano essai.service
```

```ini
[Service]
ExecStart=/bin/sleep 900

[Install]
WantedBy=default.target
```

```bash
sudo -u essai-r mkdir -p /home/essai-r/.config/systemd/user
sudo cp essai.service /home/essai-r/.config/systemd/user/
```

## ▶️ 3. Start it from your account

```bash
sleep 3
sudo systemctl --user -M essai-r@ daemon-reload
sudo systemctl --user -M essai-r@ start essai
sudo systemctl --user -M essai-r@ is-active essai
```

```text
active
```

`--user`: a user service. `-M essai-r@`: of that account.

## 🔍 4. It does not exist for the system

```bash
systemctl is-active essai
ps -o user,pid,cmd -C sleep
```

```text
inactive
USER         PID CMD
essai-r    29260 /bin/sleep 900
```

`inactive` on the system side, and the process belongs to `essai-r`.

## 🧮 5. Why it is safer

```bash
sudo -u essai-r unshare -U -r id -u
grep essai-r /etc/subuid
```

```text
0
essai-r:231072:65536
```

`unshare -U -r` opens a space where the account **believes** it is root (`0`) without being so on the machine. `/etc/subuid` reserves more numbers for its containers. To reach its engine: the `DOCKER_HOST` variable, with the socket under `/run/user/UID/`.

## 🧹 Clean up

```bash
sudo systemctl --user -M essai-r@ stop essai
sudo loginctl disable-linger essai-r
sudo loginctl terminate-user essai-r
sleep 5
sudo userdel -r essai-r
rm essai.service
```

The practice account and its service are gone.

## 🎯 The challenge

Your turn: a second engine is ready, its service must be started.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge securite-rootless
```

Connect again to work:

```bash
dsoxlab run securite-rootless
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check securite-rootless
```
