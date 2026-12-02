# The CI job of the relais stack lies

On `docker.lab`, the `/opt/lab-ci-relais/depot` Git repository holds a Compose
stack with two services. `stock` serves a value, `front` relays it with a
`relais:` prefix. The `verif` service, in the `tests` profile, queries `front`
and compares its answer with `tests/attendu.txt`. `front` takes a few seconds
to start: it loads its cache before listening.

The repository's `ci.sh` script must build the image of the commit, start the
stack, run the test and clean up. Today, it fails on a clean commit, leaves its
containers behind when it fails, collides with another job started at the same
time, and happily tests a modified tree.

## Mission

Fix `ci.sh`, then **commit it**: the checks run the committed version, in
clones of the repository.

- On a clean commit, the job returns `0`, and the test observes the value
  committed in `stock/valeur.txt`.
- When the test fails, the job returns its code, `1`.
- With an uncommitted change, the job stops with code `2` before any build, and
  names the modified file.
- Two jobs started at the same time on the same commit both succeed. Each
  Compose project name starts with `relais-ci`.
- After each job, on success as on failure, no container, network or volume of
  a `relais-ci` project is left on the engine.

Do not change `compose.yaml`, the services or the test. The starting `ci.sh`
leaves `relais-ci` containers behind on each try: remove them before running
`dsoxlab check`.

## How it is checked

The checks clone your repository and run `ci.sh` on four cases: a commit that
changes the served value, a commit that breaks the expected value, an
uncommitted change, then two clones of the same commit started together. They
read the return codes and what the test printed, then list what is left on the
engine. The clones and their images are removed after the trials.
