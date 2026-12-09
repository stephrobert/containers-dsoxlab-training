# The same application in two environments

Keep one shared file, and a small file per environment holding only the differences.

Related page: [Promote the same artifact between two environments](https://www.stephane-robert.info/en/docs/docker/promote-the-same-artifact-between-environments/).

## 🔧 Before you start

```bash
dsoxlab run compose-plusieurs-environnements
```

The lab prepares its images and the `/opt/lab-compose-env` folder. They belong to the challenge: **do not touch them during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 📝 1. The shared file

```bash
mkdir essai-env
cd essai-env
```

Everything happens in a practice folder.

It says what never changes: the image.

```bash
nano compose.yaml
```

```yaml
services:
  web:
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    environment:
      NIVEAU: base
```

## 🧩 2. One file per environment

The development differences.

```bash
nano dev.yaml
```

```yaml
services:
  web:
    environment:
      NIVEAU: developpement
    mem_limit: 64m
    ports:
      - "127.0.0.1:8101:80"
```

The production differences.

```bash
nano prod.yaml
```

```yaml
services:
  web:
    environment:
      NIVEAU: production
    mem_limit: 128m
    ports:
      - "127.0.0.1:8102:80"
```

## 🔍 3. See the merged result

```bash
docker compose -f compose.yaml -f prod.yaml config
```

```text
name: essai-env
services:
  web:
    environment:
      NIVEAU: production
    image: nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb
    mem_limit: "134217728"
    networks:
      default: null
    ports:
      - mode: ingress
        host_ip: 127.0.0.1
        target: 80
        published: "8102"
        protocol: tcp
networks:
  default:
    name: essai-env_default
```

The `-f` files are read in order: the second completes and overrides the first.

## 🚀 4. Run both side by side

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml up -d
docker compose -p essai-prod -f compose.yaml -f prod.yaml up -d
docker compose ls
```

```text
NAME                STATUS              CONFIG FILES
essai-dev           running(1)          /home/ansible/essai-env/compose.yaml,/home/ansible/essai-env/dev.yaml
essai-prod          running(1)          /home/ansible/essai-env/compose.yaml,/home/ansible/essai-env/prod.yaml
```

`-p` gives a different project name: containers and networks do not mix.

## 🪪 5. Same image, different settings

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml exec web printenv NIVEAU
docker compose -p essai-prod -f compose.yaml -f prod.yaml exec web printenv NIVEAU
docker stats --no-stream
```

```text
developpement
production
CONTAINER ID   NAME               CPU %     MEM USAGE / LIMIT   MEM %     NET I/O         BLOCK I/O         PIDS
5f21408fc53d   essai-prod-web-1   0.00%     4.766MiB / 128MiB   3.72%     966B / 84B      0B / 8.19kB       5
af0f84edd8dd   essai-dev-web-1    0.00%     4.785MiB / 64MiB    7.48%     2.52kB / 126B   45.1kB / 12.3kB   5
```

The `LIMIT` column differs too.

## 🧹 Clean up

```bash
docker compose -p essai-dev -f compose.yaml -f dev.yaml down
docker compose -p essai-prod -f compose.yaml -f prod.yaml down
cd
rm -r essai-env
```

Both practice stacks and the folder are gone.

## 🎯 The challenge

Your turn: development and production on two machines, with the same image.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge compose-plusieurs-environnements
```

Connect again to work:

```bash
dsoxlab run compose-plusieurs-environnements
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check compose-plusieurs-environnements
```
