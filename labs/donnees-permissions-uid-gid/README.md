# Why a container cannot write

A `Permission denied` on a shared folder almost always comes from user and group numbers. You will read and fix them, on a practice folder.

Related page: [Docker volume permissions: three common causes of an access denied](https://www.stephane-robert.info/en/docs/docker/volume-permissions/).

## 🔧 Before you start

```bash
dsoxlab run donnees-permissions-uid-gid
```

The lab prepares `/srv/echanges` and the `collecte`, `controle` and `visiteur` containers. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🪪 1. Who is the container?

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
docker run --rm --user 3001:3500 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a id
```

```text
uid=0(root) gid=0(root) groups=0(root),0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
uid=3001 gid=3500 groups=3500
```

Linux only knows numbers: `uid` for the user, `gid` for the group. Without `--user`, this container is root (`0`).

## ⛔ 2. Access denied

```bash
sudo mkdir /srv/essai-depot
ls -ld /srv/essai-depot
```

```text
drwxr-xr-x 2 root root 4096 Dec  8 23:03 /srv/essai-depot
```

The folder belongs to `root`, and only root can write there (`drwxr-xr-x`).

```bash
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/un
```

```text
touch: /depot/un: Permission denied
```

Mounting does not change permissions: user 3001 is neither the owner nor root.

## 👥 3. Give write access to a group

```bash
sudo chgrp 3500 /srv/essai-depot
sudo chmod 775 /srv/essai-depot
ls -ld /srv/essai-depot
```

```text
drwxrwxr-x 2 root 3500 4096 Dec  8 23:03 /srv/essai-depot
```

`chgrp` changes the folder group, `775` gives write access to this group, and only to it besides the owner.

```bash
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/un
ls -ln /srv/essai-depot
```

```text
total 0
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

## ➕ 4. A supplementary group

```bash
docker run --rm --user 3002:3002 --group-add 3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/deux
ls -ln /srv/essai-depot
```

```text
total 0
-rw-r--r-- 1 3002 3002 0 Dec  8 23:03 deux
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

`--group-add` adds a group to the container: it can write. But `deux` belongs to group `3002`, the main group of its author.

## 🧲 5. Make files inherit the folder group

```bash
sudo chmod 2775 /srv/essai-depot
ls -ld /srv/essai-depot
docker run --rm --user 3002:3002 --group-add 3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a touch /depot/trois
ls -ln /srv/essai-depot
```

```text
drwxrwsr-x 2 root 3500 4096 Dec  8 23:03 /srv/essai-depot
total 0
-rw-r--r-- 1 3002 3002 0 Dec  8 23:03 deux
-rw-r--r-- 1 3002 3500 0 Dec  8 23:03 trois
-rw-r--r-- 1 3001 3500 0 Dec  8 23:03 un
```

The leading `2` adds **setgid** (the `s` in the permissions): every new file takes the folder group. `deux`, created before, does not change.

## 📝 6. A file that already exists

```bash
echo debut | sudo tee /srv/essai-depot/journal
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo suite >> /depot/journal'
```

```text
debut
sh: can't create /depot/journal: Permission denied
```

Folder permissions do not apply to files already there: this one belongs to `root` and stays closed.

```bash
sudo chgrp 3500 /srv/essai-depot/journal
sudo chmod 664 /srv/essai-depot/journal
docker run --rm --user 3001:3500 -v /srv/essai-depot:/depot alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'echo suite >> /depot/journal'
cat /srv/essai-depot/journal
```

```text
debut
suite
```

Fix the file itself. Avoid `chmod 777`: it opens the folder to everyone.

## 🧹 Clean up

```bash
sudo rm -r /srv/essai-depot
```

The practice folder is gone.

## 🎯 The challenge

Your turn: two services must write in a shared folder, without being recreated.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge donnees-permissions-uid-gid
```

Connect again to work:

```bash
dsoxlab run donnees-permissions-uid-gid
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check donnees-permissions-uid-gid
```
