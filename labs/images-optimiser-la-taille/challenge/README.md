# An image that carries its catalogue three times

## The situation

An application serves a catalogue of about 24 MB, adapted to the site where it
runs. Yet its image weighs far more than its base and its catalogue together.

You go inside to understand, and you find nothing wrong: one catalogue, for the
right site, and the program that serves it. The Dockerfile downloads nothing,
builds nothing and has no cache to clean. The rule of the lesson, clean up in
the same instruction, finds nothing to fix here.

The megabytes are somewhere else. It is up to you to find where.

## What is asked

On `docker.lab`, a throwaway Debian 13 with the engine running. The context is
in `/opt/lab-taille/appli`:

```text
Dockerfile      it WORKS, and the image weighs far more than its content
catalogue.txt   the catalogue, marked @@SITE@@ where the site name goes
main.sh         the code, printing a token and the first line of the catalogue
```

The site is written in `/opt/lab-taille/site`. The brief is also written to
`/opt/MISSION.md`.

**Start by building the Dockerfile as it is, under the name `appli:legere`, and
by weighing.** Compare what `/opt/app` takes in the container with what the
layers above the base `lab-taille:1.0` weigh.

Then fix it, and rebuild `appli:legere`.

### 1. The image serves the catalogue of the site

`appli:legere` prints its token, and carries `/opt/app/catalogue.txt` adapted to
the site: every `@@SITE@@` marker replaced with its name, as the starting
Dockerfile does.

This check exists for a precise reason: the fastest way to lighten this image is
to stop adapting the catalogue, or to stop copying it.

### 2. It carries no heavy file the application does not read

The application reads `catalogue.txt` and `main.sh`. One more light file is
tolerated. One more heavy file, visible in `/opt/app`, is refused.

### 3. It carries no file twice

The layers above the base must not weigh more than what `/opt/app` contains,
within a margin.

The container shows nothing of that weight: it only sees the last version of
each file. The image ships every layer, and each one takes space on every disk
that pulls it.

The threshold is **computed**: `/opt/app` is weighed inside the image when the
check runs. Nothing is written in the repository.

### 4. It still derives from the base

Flattening the image (`docker export` then `docker import`) puts it in a single
layer, with no extra copy. That is refused.

A flattened image no longer shares any layer with its base. Shared layers are
what makes a registry store the base only once, and a host that already has it
download only the difference. A flattened image is stored and transferred **in
full**, for every variant.

**The size is won in the instructions, not after the fact.**

### What is not graded

How you fix it. Several ways of writing it reach the same state: what is checked
is the image and its layers.
