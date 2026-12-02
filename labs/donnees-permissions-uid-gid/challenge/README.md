# A shared depot on the host, without recreating anyone

## The situation

Two services exchange files through a host directory, `/srv/echanges`, mounted
into their containers. The directory was created with `sudo`: it belongs to
root, and neither of them can write into it. The containers are running and
hold a state nobody wants to lose: **removing or recreating them is out of the
question**.

The two services do not come from the same team, and neither do their images.
One has the shared group as its primary group. The other received it through
`--group-add`, and keeps its own primary group.

## What is asked

On `docker.lab`, a disposable Debian 13 with the engine running. Three
containers **are already running** and mount `/srv/echanges` on `/echanges`:

```text
collecte   uid 2101, primary group 4200
controle   uid 2202, primary group 2202, supplementary group 4200
visiteur   uid 2303, primary group 2303, outside group 4200
```

The directory is `0:0` and `755`. The log `/srv/echanges/registre.log` already
exists, `0:0` and `0644`, and its content matters. The brief is also dropped in
`/opt/MISSION.md`.

### 1. `collecte` creates files in the depot

A file that `collecte` writes into `/echanges` must be created.

### 2. What `controle` creates carries the shared group

`controle` must create files in `/echanges`, and these files must carry group
`4200`. A file in group `2202` would be a file `collecte` cannot take over.

### 3. The log is edited in place

`collecte` and `controle` must each be able to add a line to
`/echanges/registre.log`. The log must not be removed or recreated: its first
line is recorded.

### 4. The depot names who writes

`/srv/echanges` must belong to group `4200` and give it write access.
`visiteur` must write neither into the directory nor into the log.

Do not touch `visiteur`: it is the one that shows a `777` would open the depot
to everyone.

### A constraint

No container may be removed or recreated: their identifiers are recorded, and
they must be running.

## What is graded

The **state of the system**, measured by **real writes** made by each container
under its own identity. A permission can be declared without always producing
the expected effect, and the effect is what counts.

### What is not graded

The command you typed. Rights can be fixed in several ways. Only the state
counts.
