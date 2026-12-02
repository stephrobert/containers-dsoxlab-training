# The repository key travels with the image

On `docker.lab`, a private Git server runs in the `dsoxlab-agent-depot`
container. It listens on port `2298` of the VM and serves the repository
`ssh://git@<docker.lab-address>:2298/srv/git/outils.git`. It accepts a single
key, `/opt/lab-buildkit-agent/cle-depot`, which belongs to you.

The `/opt/lab-buildkit-agent/appli` context builds an image that clones this
repository and prints its `module.txt` file. To authenticate, its Dockerfile
copies the key into the image, then deletes it. The image works, but
the `COPY` layer still carries the private key.

## Mission

Fix the Dockerfile and build `dsoxlab-agent:finale`.

- `docker run --rm dsoxlab-agent:finale` prints the content of `module.txt`.
- The clone is signed by an SSH agent of the VM, passed to the build: no
  private key is in the layers, the history or the configuration of the image.
- The `appli` context no longer contains a private key. The key stays in
  `/opt/lab-buildkit-agent/cle-depot`.
- A build run without `--ssh` and without cache fails before the clone, with a
  BuildKit message that names the missing agent.

Pass the VM address as the `DEPOT_HOTE` build argument. The `appli/known_hosts`
file already holds the server's public key, read by the setup on the server
itself: you do not need `ssh-keyscan`.

The server and its repository are the test bench: do not change them.

## How it is checked

The checks run your image, then look for the private key in every
decompressed layer, in the history and in the context. They then change the
content of the repository and rebuild a copy of your context, without cache,
with the key loaded in an agent: the image must print the new content. Finally
they rebuild without `--ssh`, and expect BuildKit to refuse. The repository is
put back in its state after the trials.
