# A night job must not choke the front desk

On `docker.lab`, the `dsoxlab-ressources` stack is already running, declared in
`/opt/lab-compose-resources/compose.yaml`. It has two services, both on the
pinned Alpine image with `sleep infinity`, and **no limits at all**:

- `guichet` answers users;
- `traitement` is a night job that can take the whole machine.

## Mission

Edit that file, without changing the project name, the images or the commands,
and without mounts, privileges or the host cgroup namespace:

- `traitement`: memory limited to **192 MiB**, at most **32 processes**, and a
  processor **quota** of **a quarter of a core** (not a relative weight);
- `guichet`: memory limited to **96 MiB**, and **no** processor **quota**. It
  must keep all the processor it needs.

Then recreate the stack from the file. The limits must come from the
declaration: a `docker update` does not survive recreation.

## What the checks verify

They read what the kernel enforces, in each container's `/sys/fs/cgroup`, not
only what Docker displays. They run a three-second busy loop in `traitement` and
require the kernel to throttle it. Then they recreate both services and read the
limits again.

The brief is also on the machine, in `/opt/MISSION.md`.
