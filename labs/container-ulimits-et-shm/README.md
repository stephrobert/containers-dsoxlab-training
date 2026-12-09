# Open files and shared memory

Two limits are set when the container is created: the number of open files and the size of `/dev/shm`.

Related page: [Cap a container: CPU, ulimits and shared memory](https://www.stephane-robert.info/en/docs/docker/limit-a-container/).

## 🔧 Before you start

```bash
dsoxlab run container-ulimits-et-shm
```

The lab prepares the `lab-ulimits:1.0` image, used by the challenge.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📂 1. The open files limit

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n'
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -Hn'
```

```text
1024
524288
```

The first value is the **soft** limit, the one in force. The second is the **hard** limit, the most the program may grant itself.

## ✏️ 2. Change it

```bash
docker run --rm --ulimit nofile=64:128 alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n; ulimit -Hn'
```

```text
64
128
```

`--ulimit nofile=soft:hard`.

## 🧱 3. Hit the limit

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'ulimit -n 4; exec 3>/tmp/a; echo un; exec 4>/tmp/b; echo deux'
```

```text
un
sh: can't create /tmp/b: No file descriptors available
```

The program tries to open more files than allowed. This message means no file descriptor is left, not a full disk.

## 🧠 4. Default shared memory

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a df -h /dev/shm
```

```text
Filesystem                Size      Used Available Use% Mounted on
shm                      64.0M         0     64.0M   0% /dev/shm
```

`/dev/shm` looks like a disk but is memory. Its default size is small.

## 💥 5. Fill it

```bash
docker run --rm alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a dd if=/dev/zero of=/dev/shm/essai bs=1M count=100
```

```text
dd: error writing '/dev/shm/essai': No space left on device
65+0 records in
64+0 records out
67108864 bytes (64.0MB) copied, 0.017185 seconds, 3.6GB/s
```

Writing stops at the size of `/dev/shm`.

## 📏 6. Make it bigger

```bash
docker run --rm --shm-size 128m alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a sh -c 'df -h /dev/shm; dd if=/dev/zero of=/dev/shm/essai bs=1M count=100'
```

```text
Filesystem                Size      Used Available Use% Mounted on
shm                     128.0M         0    128.0M   0% /dev/shm
100+0 records in
100+0 records out
104857600 bytes (100.0MB) copied, 0.025658 seconds, 3.8GB/s
```

`--shm-size` sets the size. What is written there counts in the container memory: keep it in mind when setting `--memory`.

## 🧹 Clean up

```bash
docker ps --filter name=essai-
```

Nothing to remove: `--rm` deleted each container when it exited.

## 🎯 The challenge

Your turn: read the defaults, then start properly set containers.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge container-ulimits-et-shm
```

Connect again to work:

```bash
dsoxlab run container-ulimits-et-shm
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check container-ulimits-et-shm
```
