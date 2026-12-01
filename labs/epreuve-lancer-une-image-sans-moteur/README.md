# epreuve-lancer-une-image-sans-moteur: the level 1 assessment

## What this assessment tests

Running a published image with no container engine at all, using only the
low-level tools: skopeo to copy it, umoci to unpack a bundle, runc to run it.
It closes the "Run a container" section and explains nothing again. The
lessons that prepare it are `lire-image-oci`, `runtime-oci`,
`limiter-un-conteneur` and `conteneur-a-la-main`.

Its `lab_type: challenge` allows its `exam_passing_score`, set to **75**. The
five checks weigh the same: four out of five give 80, three out of five give
60 and fail.

## Why the expected digest is recorded at run time

The reference `docker.io/library/busybox:1.37.0` points to a multi-platform
**index**, and the assessment asks for the `linux/amd64` variant copied **by
its digest**. Writing that digest in the test would freeze it: the day the
publisher pushes the tag again, the lab would refuse correct work.

So `setup.yaml` reads the index at `run` time and records the digest of the
`linux/amd64` entry in `/root/.epreuve-sans-moteur.json`. The check compares
against that value. Measured on 2026-12-01 with skopeo 1.18.0: copying into
an OCI layout keeps that digest as is, with no option.

The check cannot tell a copy by tag from a copy by digest: on the same day,
both produce the same layout. So it verifies what can be measured, the
manifest held under the tag and its record in `digest.txt`. Copying by the
index digest, as in the `lire-image-oci` lesson, is accepted: with the
platform forced, the layout holds the same manifest. `digest.txt` expects the
`linux/amd64` manifest digest, and the statement says so, because a learner
who follows the lesson has the index digest at hand.

## Why the receipt must cover every blob

A `sha256sum` receipt that passes proves nothing if it lists only some of the
files. The check therefore does two things: it verifies that the paths in the
receipt cover every file of `image/blobs/`, then it runs `sha256sum -c` from
`image/`. Paths must be relative to `image/`, otherwise the receipt no longer
verifies once the layout is moved.

## Why the cap is read in the cgroup

Writing `memory.limit` in `config.json` does not prove that the kernel applies
it. The check starts from the PID that `runc state` reports, reads its cgroup
in `/proc/<pid>/cgroup`, then the value of `memory.max` there. It assumes no
path: measured on 2026-12-01 with runc 1.1.15, the cgroup is created under the
slice of the user who ran `sudo`, not under `system.slice`.

## Measured versions

Debian 13, runc 1.1.15, umoci 0.4.7, skopeo 1.18.0 and jq 1.7.1, pinned by
`setup.yaml`.

## What the assessment does not measure

The container network, mounts, a non-root user and seccomp profiles. It does
not ask to verify a signature either: that topic comes later in the course.
