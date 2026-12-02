# The disk fills up, and no volume is to blame

## The situation

The server raises an alert: the partition holding `/var` is filling up. Three
containers run, none has a volume, and the image they share weighs a few
megabytes. Yet the disk keeps losing space.

What fills it is the write layer of one of the containers. You have to find
which one, see what it wrote, note how much that weighs, then free the space.
The container holds a state nobody wants to lose: **removing or recreating it
is out of the question**.

## What is asked

On `docker.lab`, a disposable Debian 13 with the engine running. Three
containers **are already running**: `collecteur`, `indexeur` and `archiveur`.
The setup drew at random which one fills the disk, the file to blame and its
size: nothing carries over from one run to the next.

The three answers go in `/opt/lab-stockage/reponses.txt`, one line per entry,
with no space around the equals sign. The brief is also dropped in
`/opt/MISSION.md`.

### 1. The culprit

On the line `coupable=`, the container whose write layer weighs the most.

**Beware of apparent sizes.** A file can announce a large size without
occupying any block on the disk. Weigh the layers.

### 2. The file to blame

On the line `fichier=`, the absolute path of the file that fills the layer,
**as seen from the container**.

### 3. The layer's weight, read before acting

On the line `taille=`, what the culprit's write layer weighed, in MiB (1 MiB is
1,048,576 bytes), rounded to the integer. A difference of one unit is accepted.

Read it **before** freeing the space: afterwards it no longer says anything.

### 4. The space is freed, without recreating any container

The culprit's write layer must go back under 1 MiB. The three containers must
be the ones the setup started, and be running: their identifiers are recorded.

### A tooling tip

Looking under the engine's root, on the host, requires root. The `docker`
commands are enough for everything else.

## What is graded

The **state of the system** and the three answers, compared with what the setup
drew at random.

### What is not graded

The command you typed. The culprit, the file and the weight can be found in
several ways. Only the result and the state count.
