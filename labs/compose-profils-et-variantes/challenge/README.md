# A staging and a production drawn from the same file

## The situation

In `/opt/lab-variantes`, on `docker.lab`, a base file `compose.yaml` declares an
`app` service. Its image answers `palier=` followed by the `PALIER` environment
variable. The base file sets `PALIER=base` and publishes **no** port.

The team wants two variants of that file, without copying or editing it: one for
**staging** (`recette`), one for **production**. Production also has a backup
service, started only on demand.

## Mission

Each variant is a file added on top of the base file, and is started with
`docker compose -f compose.yaml -f compose.<variant>.yaml`. **Do not edit
`compose.yaml`**, and do not redeclare `app`'s image or command in the
variants: they come from the base file.

1. **`compose.recette.yaml`**: `app` gets `PALIER=recette` and publishes its
   port `8080` on `127.0.0.1:18085`.
2. **`compose.production.yaml`**: `app` gets `PALIER=production` and publishes
   its port `8080` on `127.0.0.1:18086`. It also declares a **`sauvegarde`**
   service, with the same image as `app`, that only exists under the
   **`sauvegarde`** profile.
3. Leave **production** running, in the Compose project `dsoxlab-variantes`.

## What the checks verify

They read each variant's effective configuration, then the service that
answers:

- staging, started in a separate project, answers `palier=recette` on port
  18085;
- production is running and answers `palier=production` on port 18086;
- `sauvegarde` appears with `--profile sauvegarde` on production, and nowhere
  else;
- the base file is untouched, and no variant copies `app`'s image or command.

The brief is also on the machine, in `/opt/lab-variantes/MISSION.md`.
