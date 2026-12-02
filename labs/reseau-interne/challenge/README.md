# Isolate without recreating

## The situation

Five containers run in production on `docker.lab`. They hold a state nobody
wants to lose: **none of them may be recreated**. Three requests arrive anyway.

Security wants `trieur`, which processes files dropped by customers, to reach
nothing any more. The application team wants `stock` to be reachable only by
`calcul`, and neither of them to get out. And `guichet`, the customers' entry
point, must read `stock` while keeping its access to the outside.

The lesson recreates its containers with the right option from the start.
That is not allowed here: everything happens on the running containers.

## What is asked

On `docker.lab`, a disposable Debian 13 with the engine running. The five
containers are built on `lab-isolation:1.0`, which listens on its port 80 and
answers a token. They are all on the default network, so they all get out, and
none resolves another one's name.

```text
dehors    THE WITNESS, published on the routable address. DO NOT TOUCH IT.
trieur    must have NO network any more
stock     must be CONFINED with calcul
calcul    must reach stock BY ITS NAME, without getting out
guichet   must reach stock BY ITS NAME, and STILL get out
```

The brief and the machine's routable address are in `/opt/MISSION.md`.

### 1. `trieur` has no network interface left

Besides the loopback, nothing must remain. The check reads the interfaces
**inside** the container.

### 2. `trieur` does not reach `dehors`

This is the consequence, and it is measured separately: the first check reads
the configuration, this one tests what the container can do.

### 3. A network `quarantaine`, internal, in 172.29.19.0/24

Internal: its members have no default route. The subnet is imposed.

### 4. `stock` and `calcul` talk without getting out

- both are on `quarantaine`;
- `calcul` reaches `stock` **by its name**;
- neither of them reaches `dehors`.

### 5. `guichet` reaches `stock` and still gets out

- `guichet` reaches `stock` **by its name**;
- `guichet` still reaches `dehors`.

### What to know before starting

**Every check compares the container's identifier with the one the setup
recorded.** A container removed then relaunched, even under the same name, is
refused.

The network of a running container is changed with `docker network connect`
and `docker network disconnect`. A container can belong to several networks at
once. It keeps one interface, and one route, per network.

### Do not touch `dehors`

It is the witness of what lies outside the network. The checks verify that it
runs and answers from the host: without it, "does not reach `dehors`" would
prove nothing.

### A tooling tip

Read the answer, not just the exit code: `docker exec <name> nc -w 3 <target>
80` must print a token. To understand a way out that persists, look at the
container's routing table: `docker exec <name> ip route`.

## What is graded

The **state of the system**, on the containers recorded by the setup: their
interfaces, their networks, what they reach and what they do not.

### What is not graded

The commands you typed, and their order.
