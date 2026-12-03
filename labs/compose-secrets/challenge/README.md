# Two services, two keys, and a rotation that keeps its way back

Image `dsoxlab-compose-secret:agent` is ready on `docker.lab`. When it starts, it
reads `/run/secrets/cle`, writes only its SHA-256 to `/tmp/fingerprint`, then
stays running. It never reads the key again. No container is running.

The vault `/opt/lab-compose-secret/coffre/` holds three training keys:

- `sauvegarde.txt`, the key of the backup service;
- `export.txt`, the current key of the export service;
- `export-2.txt`, the key that must replace it.

## Mission

Write `/opt/lab-compose-secret/compose.yaml`, project `dsoxlab-compose-secrets`.
Run two services, `sauvegarde` and `export`, both with the supplied image and
command.

- Each service reads **its own** key at `/run/secrets/cle`, read-only, and does
  not see the other one's. Declare the keys as top-level file-based Compose
  secrets.
- `sauvegarde` consumes `coffre/sauvegarde.txt`.
- `export` consumes the next key, `coffre/export-2.txt`. Make that change in the
  declaration. Do not rewrite, rename or delete any file of the vault:
  `export.txt` must stay intact, it is the way back if the new key fails.

No service has any other mount. Use no environment variable, no copy into an
image and no replacement command. No key may be readable in the containers'
metadata, the configuration rendered by Compose, the logs or a container's
exported filesystem.

The declaration must recreate both services without a build or a pull, and each
one must read the right key again when it starts.

Compose file-based secrets are host files mounted into the container, not an
encrypted store. Root on the host and members of the `docker` group can always
read them.

The brief is also written to `/opt/MISSION.md`.
