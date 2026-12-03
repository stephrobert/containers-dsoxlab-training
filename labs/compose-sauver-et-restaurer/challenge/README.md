# Bring the herbarium back from its nightly backups

The botanical conservatory keeps its digital herbarium in a Compose stack named
`herbier`: a PostgreSQL database that holds the `specimens` catalogue, and an
nginx front end that serves the scanned plates.

Last night, the machine that ran the stack was lost. Containers, volumes and
configuration are gone. What remains is the nightly backups, and a note from the
team: the backup disk filled up one night this week.

## Starting point

Everything is in `/opt/lab-sauver-restaurer/nuit`, mode 0700:

| File | Content | Format |
| --- | --- | --- |
| `base-lundi.dump` | the `herbier` database, backed up on Monday | `pg_dump -Fc` custom format |
| `base-mardi.dump` | the `herbier` database, backed up on Tuesday | `pg_dump -Fc` custom format |
| `roles.sql` | the PostgreSQL server roles | plain SQL, produced by `pg_dumpall --roles-only` |
| `planches.tar.gz` | the content of the `planches` volume | gzipped tar, taken at the volume root (`tar cz -C <volume> .`) |
| `config.tar.gz` | the `herbier/` folder: `compose.yaml`, `.env`, `vitrine/`, `secrets/` | gzipped tar, taken from `/opt/lab-sauver-restaurer` |

The dumps do not contain the roles: a role belongs to the server, not to the
database.

`/opt/lab-sauver-restaurer/sauvegardes` is empty, mode 0700.

## What you must do

1. **Bring up** the `herbier` stack from its configuration. It serves its plates
   on `http://127.0.0.1:18530/`.
2. **Restore the database** from the last **complete** backup, with the read
   permission of the `lecteur` role on the `specimens` table.
3. **Restore all the plates** into the volume the front end serves.
4. **Back up the restored stack** into `/opt/lab-sauver-restaurer/sauvegardes`,
   in `pg_dump -Fc` format, and check that this file reads back in full.

The brief is also on the machine, in `/opt/lab-sauver-restaurer/MISSION.md`.

## How it is checked

Five checks of equal weight. They look at what the stack serves, not at the
commands you typed.

1. The `herbier` stack runs `depot` and `vitrine`, and
   `http://127.0.0.1:18530/` answers.
2. The content of `specimens` is the one of the last complete backup. The
   comparison uses a fingerprint of the content, not the row count.
3. The `lecteur` role exists and can read `specimens`.
4. The volume mounted by the front end holds every plate of the archive, byte
   for byte, and the witness plate is served on port 18530.
5. A file in `sauvegardes/` is a `pg_dump -Fc` dump of the restored stack, which
   reads back in full in a separate PostgreSQL container. A copy of a nightly
   dump does not count.

Four hints, from the vaguest to the most explicit. They cost points:

```bash
dsoxlab hint compose-sauver-et-restaurer
```
