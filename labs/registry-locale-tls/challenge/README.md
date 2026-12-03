# A registry signed by an intermediate authority

On `docker.lab`, `dsoxlab-tls-registry` already serves a product from its
storage, but only over HTTP. The name `registry-tls.lab.test` points to **the
network address of the VM**, port `15443`, not to the loopback. So Docker
refuses the registry until TLS and its trust are configured.

The purchasing department had the registry certificate signed by its PKI: a
**root**, which signs an **intermediate** authority, which signs the registry
certificate. The company's hosts only know the root.

The workshop `/opt/lab-registry-tls` contains:

- `config.yml`, mounted on `/etc/distribution/config.yml` in the container;
- `certs/`, mounted on `/certs` in the container:
  - `server.crt` and `server.key`, the registry certificate and its key;
  - `intermediaire.crt`, the authority that signed `server.crt`;
  - `racine.crt`, the authority that signed `intermediaire.crt`;
- `data/`, the existing storage, to be kept.

## Mission

- Serve the registry over TLS and restart it.
- A client that only knows the root must be able to verify it.
- Trust the **root** in the Docker trust directory specific to
  `registry-tls.lab.test:15443`.
- Make `docker pull registry-tls.lab.test:15443/catalogue/appli:1.0` succeed.
  The product now only exists in the registry storage.
- The certificate must be verified: no `insecure-registries` exception, no
  `curl -k`, no name resolved to the loopback.

To verify the registry the way a company host would:

```bash
curl --noproxy '*' --cacert /opt/lab-registry-tls/certs/racine.crt \
  https://registry-tls.lab.test:15443/v2/
```

Do not modify the supplied certificates, do not sign anything yourself. The lab
contacts no public registry for the checks.

The brief is also written to `/opt/MISSION.md`.
