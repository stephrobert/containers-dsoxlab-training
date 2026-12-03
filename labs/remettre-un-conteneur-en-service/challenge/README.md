# The shop cannot find its catalogue

## The situation

On Friday, two teams deployed their services on the same machine, each on their
own, each with their own commands. On Monday morning the online shop shows an
error page: it cannot find its catalogue any more.

The database container is running. The application container is running. Both
answer when questioned from the inside. And yet the application reaches nothing.

The weekly audit, which arrived the same morning, adds an apparently unrelated
line: **the database is reachable from the outside**.

## What is in place

```text
boutique    the application. It looks for its database under the name `base`,
            hardcoded in its configuration, and that name cannot change.

catalogue   the database. It listens on its port 80 and answers a token.
```

Both are built on the image `lab-diagnostic:1.0`.

## What is expected at the end

1. From `boutique`, the name `base` resolves to an address `catalogue` actually
   carries.
2. From `boutique`, a connection to `base` port 80 returns the token.
3. `catalogue` publishes **no** port.
4. From `boutique`, the name `catalogue` resolves **as well**: operations must
   keep designating the container by its real name.
5. Preserve the supplied image and mount `dsoxlab-diagnostic-data` at `/data`.
   Implement executable `/opt/lab-remise-en-service/recreate.sh`, without arguments.
   It actually replaces `catalogue` without losing a fresh value written to
   `/data/jeton`; the replacement serves that exact value from `boutique`
   and remains unexposed. Label any added network
   `dsoxlab.lab=remettre-un-conteneur-en-service`; no global prune is permitted.
6. `catalogue` reads its rate grid in `/etc/tarifs/`. The reference grid is on
   the host, in `/opt/lab-remise-en-service/tarifs/`: it must read it, without
   being able to change it.

The brief is also written to `/opt/MISSION.md`.

## This is an assessment

**Nothing will be explained to you again.** The networking labs of the course
taught what is needed: the default network and its limits, a dedicated network
and its name resolution, port publishing and its three postures. This one
measures.

Six checks of equal weight, **75 points to pass**, and everything is graded on
the real state of the engine. The checks' messages name the symptom, not the
move: making the link is your job.
The course's data-preservation requirement is critical: reaching the numerical
threshold alone does not replace success on that requirement.

Four hints exist, from the vaguest to the most explicit, and they cost points.

## Two pieces of advice that are not hints

Keep the containers' **names**: the checks look for them by name, and the fourth
point already tells you why.

And do not settle for a connection that succeeds to conclude that a service
answers. Docker's proxy accepts a connection before anything is listening: read
the answer. That is true in this lab as in your production.

## What is asked

On `docker.lab`, a throwaway Debian 13 with the engine running.

```text
boutique    the application. It looks for its database under the name `base`,
            hardcoded in its configuration, and that name cannot change.

catalogue   the database. It listens on its port 80 and answers a token.
```

Both are running, both answer when questioned from the inside, and the
application reaches nothing. The audit also reports that the database is
reachable from the outside.

### The six checks

**1. From `boutique`, the name `base` resolves**, to an address `catalogue`
actually carries.

A name pointing elsewhere is worse than no name: the application would talk to
something else.

**2. From `boutique`, a connection to `base` port 80 returns the token.**

This check is separate from the first because their causes differ: resolving is
not reaching.

**3. `catalogue` publishes no port.**

That is the audit's line. A database has no reason to be reachable from the
outside: its application reaches it through the container network.

**4. From `boutique`, the name `catalogue` resolves as well.**

Operations must keep designating the container by its real name. That is a
requirement, not a detail: the application has its own name, operations keeps
theirs.
**5. Actual replacement preserves fresh business data.**

Keep the supplied image and `dsoxlab-diagnostic-data` mounted at `/data`.
Implement `/opt/lab-remise-en-service/recreate.sh`; the new container must serve the
fresh `/data/jeton` value through the corrected application path without exposure.
Added networks carry `dsoxlab.lab=remettre-un-conteneur-en-service`; no global prune.

**6. The host grid is read, without being changeable.**

`catalogue` reads its grid in `/etc/tarifs/`, and the reference grid is on the
host, in `/opt/lab-remise-en-service/tarifs/`. The container reads it as it is,
it cannot write there, and the host copy stays the one supplied.

### This is an assessment

**Nothing will be explained to you again.** The networking and storage labs of
the course taught what is needed. This one measures.

Six checks of equal weight, **75 points to pass**. The checks' messages name
the symptom, never the move: making the link is the work.
The numerical threshold does not waive critical data preservation in the course.

Four hints exist, from the vaguest to the most explicit, and they cost points.
The last one names the mistakes that let success be believed.

### Two things that are not hints

Keep the containers' **names**: the checks look for them by name, and the fourth
point already tells you why.

And to conclude that a service answers, **read the answer**. Docker's proxy
accepts a connection before anything is listening: `nc -w 3 <target> 80` must
print a `jeton=` line.

### What is not graded

The path. Recreating a container, attaching then detaching it, creating a third
network: anything leading to the required state counts. The checks name no
network.
