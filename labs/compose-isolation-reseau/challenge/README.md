# A counter queries two services that ignore each other

Three local images are ready on `docker.lab`, but no container is running:

- `dsoxlab-compose-net:guichet` relays `/cgi-bin/stock` to
  `http://stock:8080/value.txt` and `/cgi-bin/tarifs` to
  `http://tarifs:8080/value.txt`;
- `dsoxlab-compose-net:stock` serves `/value.txt` on port `8080`;
- `dsoxlab-compose-net:tarifs` serves `/value.txt` on port `8080`.

`stock` and `tarifs` belong to two different teams. The counter must be able to
query both, but a breach in one must not give access to the other.

## Mission

Write `/opt/lab-compose-net/compose.yaml`, project `dsoxlab-isolation-reseau`.
Declare exactly three services named `guichet`, `stock` and `tarifs` with their
supplied images and commands, without mounts, privileged mode or extra
capabilities.

- `stock` and `tarifs` must not reach each other, neither by name nor by the
  other's IP address.
- Neither `stock` nor `tarifs` may have a way out of the machine.
- The counter reaches both.
- Publish only port `8080` of `guichet`, on `127.0.0.1:18088`.
  `http://127.0.0.1:18088/cgi-bin/stock` and
  `http://127.0.0.1:18088/cgi-bin/tarifs` must return the live values.

Use bridge networks managed by Compose. Do not attach any service to a network
it does not need. Keep name-based discovery: do not pin IP addresses and do not
touch Docker's firewall. The declaration must recreate every service without a
build, a pull or a manual step.

The checks temporarily change both values, then restore them. They replay the
isolation trial after a forced recreation of the three services.

The brief is also written to `/opt/MISSION.md`.
