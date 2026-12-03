# Container labs

**Language:** [English](./README.md) · [Français](./README.fr.md)

[![CI](https://github.com/stephrobert/containers-dsoxlab-training/actions/workflows/ci.yml/badge.svg)](https://github.com/stephrobert/containers-dsoxlab-training/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/stephrobert/containers-dsoxlab-training?label=OpenSSF%20Scorecard)](https://securityscorecards.dev/viewer/?uri=github.com/stephrobert/containers-dsoxlab-training)
[![Plumber compliance](https://score.getplumber.io/github.com/stephrobert/containers-dsoxlab-training.svg)](https://score.getplumber.io/github.com/stephrobert/containers-dsoxlab-training)
[![SLSA 3](https://slsa.dev/images/gh-badge-level3.svg)](https://slsa.dev)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](./LICENSE)

A catalogue of **verifiable labs** for the Containers course on
[www.stephane-robert.info](https://www.stephane-robert.info/docs/conteneurs/),
driven by the [dsoxlab](https://github.com/stephrobert/dsoxlab) CLI.

## What it is

A set of exercises that **measure** what you can do. Each lab lays down a
starting state, gives you a situation, and checks the result by querying the
Docker engine: the image built, its size, the user running it, the container's
mounts, what the application answers.

**You do not need to know how to program**: every lab provides the code it
needs. You work on the image, the runtime, the network, storage, distribution
and hardening.

Each module ends with a **test**: five checks of equal weight, a pass mark of 75
out of 100, four hints that cost points, and one critical requirement that no
total makes up for. A test grades the system's **final state**, never the
commands typed: two paths reaching the same state get the same mark.

## What it is not

**It is not a course.** The courses live on the blog, and this repository does
not rewrite them:

```text
www.stephane-robert.info     explains, teaches
this repository               makes you practise, measures, proves
```

Every lab carries a `doc_url` to the lesson it proves, anchored on the exact
section. If a lab resists you, the lesson is one click away.

**It is not a Kubernetes course.** Kubernetes has its own catalogue,
[kubernetes-dsoxlab-training](https://github.com/stephrobert/kubernetes-dsoxlab-training),
with CKA, CKAD and CKS labs on a real kubeadm cluster. Nothing here mentions
`kubectl`, Helm or manifests.

**It is not a full DevSecOps course.** Trivy, Cosign, GitHub Actions and GitLab
CI appear when a container skill calls for them, and no further: they have
their own guides.

## Requirements

| What you need | Why |
| --- | --- |
| **The provisioned Docker VM** | every lab queries its engine; no workstation Docker is required |
| **`uv`** | it installs dsoxlab and the catalogue's tooling |
| **`mise`**, optional | it provides hadolint, dive and trivy at pinned versions |

`infra/bootstrap.yaml` installs Docker and its tooling in the provisioned VMs.
The first lab checks that baseline. Labs needing simultaneous hosts declare
roles on their runtime target; the catalogue table indicates the required
number of VMs.

## Install

```bash
# 1. dsoxlab, the tool that runs the labs
uv tool install dsoxlab

# 2. this catalogue
git clone https://github.com/stephrobert/containers-dsoxlab-training.git
cd containers-dsoxlab-training

# 3. the pinned tooling, optional but recommended
mise install
```

Every lab runs inside a **throwaway virtual machine**, which
`dsoxlab provision` brings up for you and `dsoxlab destroy` removes. You
install nothing on your own machine, Docker included: provisioning installs
the engine in Debian 13. Allow a few minutes
of provisioning before the first lab.

### Your first lab, in five minutes

```bash
export LAB_HOME=$PWD

dsoxlab list-labs                        # what the catalogue holds
dsoxlab provision                       # prepare the VM baseline
dsoxlab run       docker-verifier-son-moteur  # lay down the starting point
dsoxlab challenge docker-verifier-son-moteur  # the mission
# ... you work in challenge/work ...
dsoxlab check     docker-verifier-son-moteur  # the score
```

### Keeping it up to date

```bash
uv tool upgrade dsoxlab        # the engine, published on PyPI
git -C <this repo> pull        # the catalogue
```

The engine and the catalogue move independently: a new `dsoxlab` never requires
re-cloning the labs, and new labs never require upgrading the tool, as long as
the contract version matches.

## How it works

### The engine, documented where it lives

This catalog is played by `dsoxlab`, which documents its own contract and
commands. This README does not repeat them, so that it cannot drift when the
engine changes (dsoxlab issue #201):

- the contract: `meta.yml`, `lab.yaml`, `lab.<lang>.yaml`, the runtimes and
  their fields: [contract](https://github.com/stephrobert/dsoxlab/blob/main/docs/contract-v1.md);
- the commands and the life of a lab, from `run` to `check`:
  [commands](https://github.com/stephrobert/dsoxlab/blob/main/docs/commands.md) and [playing a lab](https://github.com/stephrobert/dsoxlab/blob/main/docs/learner.md);
- writing a lab, and what `validate-structure` checks:
  [catalog author guide](https://github.com/stephrobert/dsoxlab/blob/main/docs/catalog-author.md).

`meta.yml` orders the eight sections shown by `list-labs`, which carry the
ids of the course modules, plus the Swarm path declared outside the course.
The sections declared there with no lab yet are exactly how this catalogue
states what it still owes.

Every lab here is `vm`: `dsoxlab run` plays the lab's `setup.yaml` on the
machine and opens the session there, and `dsoxlab clean` plays its
`cleanup.yaml`. Nothing is copied into a local `challenge/work`.

### Runtimes

| Runtime | What the lab asks for |
|---|---|
| `vm` | a throwaway Debian 13, brought up by `dsoxlab provision` and torn down by `dsoxlab destroy`. The lab installs Docker there; the tests inspect the images, containers and networks that this engine actually holds. |

**You do not install Docker on your own machine.** That is a decision of this
catalogue, taken on 2026-10-28: a virtual machine is thrown away, whereas a
Docker daemon left on your working machine stays, with its `docker` group, its
service and its images. The labs therefore cost you a `dsoxlab provision` of a
few minutes, and nothing else.

In exchange they can teach what a container on your own machine could not: the
daemon configuration, rootless mode, seccomp, AppArmor, the firewall, a
registry with its certificate. And a lab that fills the disk on purpose fills
its own.

### The validation model

**The tests read state, never your commands.**

You reach the result by whatever path you like. A test in this catalogue looks
like this:

```python
assert inspecter_image(tag)["Config"]["ExposedPorts"]   # what the image declares
code, body = conteneur.repondre("/health")              # what the application returns
assert conteneur.utilisateur() != "0"                   # who actually runs it
```

And never like this:

```python
assert "docker build" in history   # which proves nothing
```

### Scoring, hints, progress

**Hints cost points, and that is deliberate.**

Four hints per lab, from the vaguest to the most explicit. Each one costs. The
last names the tool that shows the fault when everything looks right without
being right, but none gives the Dockerfile away.

### Three levels of exercise

| Type | What you get |
| --- | --- |
| `lab` | an explanation and a focused mission |
| `challenge` | an objective and constraints, no recipe |
| `capstone` | a real situation, and the problem is not announced |

You progressively lose the guidance. That is the point of the path.

## Docker, Compose, Swarm: three distinct blocks

| Block | What it teaches | What it requires |
| --- | --- | --- |
| **Docker** | images, runtime, data, network, security, internals | a throwaway VM |
| **Compose** | a multi-service application, described and diagnosed | the same VM |
| **Swarm** | a distributed orchestrator: Raft, quorum, overlay, secrets | several VMs |

Swarm is an **advanced, clearly separate path**. It is not a stepping stone to
Kubernetes in this repository: it is an orchestrator in its own right, with its
consensus and its control state to protect.

## The catalogue

<!-- LABS:START -->
### Isolate a process

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `conteneur-fabriquer-a-la-main` | Build a container by hand with the kernel's own tools | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/conteneur-a-la-main/) |
| `conteneur-limiter-a-la-main` | Limit a hand-made container with cgroups and capabilities | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/limiter-un-conteneur/) |

### Read an image

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `image-lire-a-la-main` | Read an OCI image by hand and find an altered blob | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/lire-image-oci/) |

### Run a container

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `runtime-lancer-un-bundle` | Run an OCI bundle with runc, read-only and detached | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/runtime-oci/) |
| `runtime-qui-appelle-qui` | Read who calls whom: Podman, conmon, containerd and its shim | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/runtime-moteur-orchestrateur/) |
| `epreuve-lancer-une-image-sans-moteur` | Run an image without an engine | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/en/docs/conteneurisation/exam-run-an-image-without-an-engine/) |

### Use containers

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `docker-verifier-son-moteur` | Is the engine actually working? Four answers, not one | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/installation/#comment-vérifier-que-linstallation-est-juste-) |
| `docker-premier-conteneur` | Run, stop, remove: three verbs that do not overlap | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/#comment-lister-arrêter-et-supprimer-un-conteneur-) |
| `docker-cycle-de-vie` | The life cycle: restarting is not recreating | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/) |
| `container-entrypoint-et-cmd` | ENTRYPOINT and CMD: which one do your arguments replace? | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cli/#entrypoint-et-cmd--que-remplacent-vos-arguments-) |
| `container-signaux-et-pid-1` | Who is PID 1 decides whether your container stops or gets killed | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/cycle-de-vie-et-signaux/) |
| `docker-inspecter-un-conteneur` | Interrogate a running container | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/inspecter-un-conteneur/) |
| `epreuve-mettre-un-service-en-marche` | Nothing runs on this host | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/mettre-un-service-en-marche/#passer-lépreuve) |
| `docker-anatomie-dune-image` | The anatomy of an image: layers, sharing, configuration | c1 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/anatomie/) |
| `reseau-bridge-par-defaut` | The default network, and what it does not do | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/) |
| `reseau-bridge-dedie` | A network of your own: naming and isolating | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/network/) |
| `reseau-publication-de-ports` | Publishing a port, and only where it belongs | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/) |
| `reseau-interne` | Two isolations that are not alike | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/reseau-interne/#mettre-en-pratique) |
| `epreuve-exposer-sans-exposer-sa-base` | Expose an application without exposing its database | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/relier-deux-conteneurs/#passer-lépreuve) |
| `donnees-volumes-et-montages` | Where data survives: the three kinds of mount | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/) |
| `donnees-permissions-uid-gid` | Two containers, one volume, rights that hold | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/droits-sur-un-volume/) |
| `container-arret-transactionnel` | Finish an HTTP transaction before stopping | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/racine-en-lecture-seule/#mettre-en-pratique) |
| `epreuve-remettre-trois-conteneurs-en-service` | Three containers down, three different causes | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/remettre-trois-conteneurs-en-service/#passer-lépreuve) |
| `remettre-un-conteneur-en-service` | The shop cannot find its catalogue | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/1-remettre-un-conteneur-en-service/#passer-lépreuve) |

### Measure isolation, and put a container back in service

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `internes-namespaces` | A namespace is a view, not a wall | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/sous-le-capot/) |
| `internes-cgroups-v2` | Cgroups: what a container may consume | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/sous-le-capot/) |
| `internes-stockage-des-images` | Where Docker stores a container's files | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/volumes/) |
| `internes-chaine-dexecution` | Who really starts a container | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/chaine-d-execution/#mettre-en-pratique) |
| `container-limite-cpu` | Capping a processor, and proving it | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/brider-un-conteneur/#mettre-en-pratique) |
| `container-ulimits-et-shm` | Shared memory and descriptors | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/brider-un-conteneur/#mettre-en-pratique) |
| `troubleshoot-exit-127` | Three failures, three exit codes to read | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/execution-depannage/#que-signifient-les-codes-125-126-et-127-) |
| `troubleshoot-conflit-de-port` | Two port conflicts, two causes | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/publier-un-port/) |
| `troubleshoot-permission-refusee` | Three refused accesses, three causes | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/droits-sur-un-volume/) |
| `troubleshoot-boucle-de-redemarrage` | A restart loop, and two outcomes | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/execution-depannage/#comment-arrêter-une-boucle-de-redémarrage-) |
| `epreuve-contenir-un-conteneur-gourmand` | The batch job that takes the host down with it | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/contenir-un-conteneur-gourmand/#passer-lépreuve) |

### Build images

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `images-identifier-image` | Image identity: the tag lies, the digest does not | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/identite-d-une-image/#mettre-en-pratique) |
| `images-ordre-des-couches` | The same Dockerfile, and a cache that finally serves | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/#mettre-en-pratique) |
| `images-contexte-de-build` | A file that exists, and cannot be found | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/ecrire-dockerfile/#mettre-en-pratique) |
| `images-optimiser-la-taille` | What a layer keeps | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/optimiser-taille-image/) |
| `images-migrer-vers-alpine` | Changing base is not changing a line | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/choisir-une-image-de-base/) |
| `images-build-multi-etapes` | What comes from the base cannot be removed | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/build-multi-etapes/#mettre-en-pratique) |
| `images-non-root` | USER changes the identity, and no right | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/utilisateur-et-permissions/) |
| `images-healthcheck` | 'Up' says nothing about the service | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/tester-une-image/#mettre-en-pratique) |
| `images-tester-le-contrat` | Write the tests that turn a broken image away | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/tester-une-image/#mettre-en-pratique) |
| `buildkit-cache-monte` | Reuse dependencies when the build step runs again | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/dockerfile-bonnes-pratiques/#mettre-en-pratique) |
| `buildkit-cloner-par-l-agent-ssh` | Clone a private repository during the build through the SSH agent | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/en/docs/docker/build-with-secrets-and-private-access/#practice) |
| `buildkit-secret-de-build` | Fetch a private dependency without shipping the build secret | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/build/buildkit/#mettre-en-pratique) |
| `images-compiler-en-croise-multi-architecture` | Cross-compile an image for amd64 and arm64 without emulation | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/en/docs/docker/build-an-image-for-several-architectures/#practice) |
| `images-multi-architecture` | Publish two architectures and execute both | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/multi-architecture/#mettre-en-pratique) |
| `epreuve-livrer-une-premiere-image` | Deliver a first image worth publishing | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epreuves/livrer-une-premiere-image/#passer-lépreuve) |

### Distribute images

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `registry-tag-push-pull` | Publish an image that another client can really pull | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/registres/docker-hub/#mettre-en-pratique) |
| `registry-tag-contre-digest` | Recover the original release after its tag has moved | c2 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/registres/docker-hub/#mettre-en-pratique) |
| `images-epingler-par-digest` | Keep a rebuild on its approved base when a tag moves | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epingler-et-livrer-hors-ligne/#mettre-en-pratique) |
| `registry-locale-tls` | Serve a trusted registry and pull without disabling TLS checks | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/registres/distribution/#mettre-en-pratique) |
| `registry-authentification` | Protect a TLS registry with authentication | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/registres/distribution/#mettre-en-pratique) |
| `registry-droits-minimaux` | Grant minimal registry scopes to a publisher and a separate reader | c2 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epreuves/livrer-une-image-utilisable-ailleurs/#quel-entraînement-avant-lépreuve-) |
| `images-exporter-sans-demon` | Export an image without the daemon, and keep what must survive | c3 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/exporter-sans-demon-avec-skopeo/#mettre-en-pratique) |
| `registry-air-gap` | Deliver a complete image without its source registry | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epingler-et-livrer-hors-ligne/#mettre-en-pratique) |
| `epreuve-livrer-une-image` | Deliver an image a bare client can actually run | c2 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epreuves/livrer-une-image-utilisable-ailleurs/#passer-lépreuve) |
| `epreuve-reconstruire-une-image-pour-deux-architectures` | One image, four demands, two architectures | c5 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epreuves/reconstruire-une-image-pour-deux-architectures/#passer-lépreuve) |

### Describe an application with Compose

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `compose-premiere-stack` | Start and recreate a two-service Compose application | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/#mettre-en-pratique) |
| `compose-resolution-des-variables` | Resolve Compose variables without mixing environments | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/variables-et-environnements/#mettre-en-pratique) |
| `compose-isolation-reseau` | Isolate two services behind one counter with Compose networks | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/reseaux/#mettre-en-pratique) |
| `compose-persistance` | Keep application data across Compose recreation | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/donnees-persistantes/#mettre-en-pratique) |
| `compose-tache-de-migration` | Gate application startup on a successful migration | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sante-et-ordre-de-demarrage/#mettre-en-pratique) |
| `compose-secrets` | Give each Compose service its own secret, and rotate one | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/secrets/#mettre-en-pratique) |
| `compose-sante-et-dependances` | Wait for readiness, not just a running container | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sante-et-ordre-de-demarrage/#mettre-en-pratique) |
| `compose-ressources` | Cap a night job without choking the front desk with Compose budgets | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/ressources-et-redemarrage/#mettre-en-pratique) |
| `compose-plusieurs-environnements` | Deploy isolated development and production Compose projects | c6 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/promouvoir-un-artefact/#mettre-en-pratique) |
| `compose-profils-et-variantes` | Derive a staging and a production from one Compose base file | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/variantes-de-deploiement/) |
| `epreuve-fiabiliser-une-stack` | The stack that only works on the second try | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/epreuves/fiabiliser-une-stack/#passer-lépreuve) |

### Operate a Compose application

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `compose-retour-arriere` | Roll back a release, and refuse the one that would lose data | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/mettre-a-jour-et-revenir-en-arriere/) |
| `compose-correlation-et-saturation` | Correlate business requests and attribute CPU saturation | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/journaux-et-saturation/#mettre-en-pratique) |
| `compose-sauver-et-restaurer` | Bring a Compose stack back from its nightly backups | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/sauvegarder-et-restaurer/) |
| `epreuve-remettre-une-stack-en-service` | Bring a Compose stack back into service | c4 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/epreuves/remettre-une-stack-en-service/#passer-lépreuve) |
| `epreuve-restaurer-une-stack` | Restore a stack on another host, data included | c4 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/docker-compose/epreuves/3-exploiter-et-restaurer-une-stack/#passer-lépreuve) |

### Administer and harden a Docker host

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `docker-configurer-le-demon` | Configure persistent Docker log defaults | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/daemon-config/#mettre-en-pratique) |
| `docker-contexte-ssh` | Create an SSH Docker context | c6 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/daemon-config/#mettre-en-pratique) |
| `docker-rotation-des-journaux` | Rotate one container log | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/journaux-et-espace-disque/#mettre-en-pratique) |
| `docker-mettre-a-jour-le-moteur` | Move the engine up without the gateway noticing | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/mettre-a-jour-le-moteur/#mettre-en-pratique) |
| `securite-groupe-docker` | Remove an unnecessary Docker grant | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/retirer-les-acces-directs/#mettre-en-pratique) |
| `securite-socket-lecture-seule` | Remove direct Docker socket access | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/retirer-les-acces-directs/#mettre-en-pratique) |
| `securite-socket-proxy` | Restrict a Docker API socket proxy | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/socket-proxy/) |
| `securite-rootless` | Qualify a rootless Docker engine | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/rootless/#mettre-en-pratique) |
| `securite-capabilities` | Give a service back the one capability it really needs | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/securite/#mettre-en-pratique) |
| `securite-no-new-privileges` | Prevent privilege gain at runtime | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/securite/#mettre-en-pratique) |
| `securite-seccomp` | Measure a targeted seccomp syscall denial | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/seccomp-et-apparmor/#mettre-en-pratique) |
| `securite-apparmor` | Write an AppArmor policy that refuses by default | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/seccomp-et-apparmor/#mettre-en-pratique) |
| `container-systeme-en-lecture-seule` | Use a read-only container root filesystem | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/racine-en-lecture-seule/#mettre-en-pratique) |
| `reseau-pare-feu-cible` | Repair one routed firewall path without dropping protections | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/reseau-et-pare-feu/#mettre-en-pratique) |
| `container-limite-de-processus` | Bound the container process count | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/memoire-et-taches/#mettre-en-pratique) |
| `secrets-au-runtime` | Keep a runtime token out of Env | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/secrets/#mettre-en-pratique) |
| `container-memoire-et-oom` | Set a hard memory ceiling | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/memoire-et-taches/#mettre-en-pratique) |
| `troubleshoot-disque-plein` | Recover space in a bounded ENOSPC sandbox | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/journaux-et-espace-disque/#mettre-en-pratique) |
| `donnees-volume-orphelin` | Recover retained orphan data and remove only disposable data | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/donnees-orphelines/#mettre-en-pratique) |
| `epreuve-reprendre-un-hote-docker` | Take over a Docker host nobody has maintained | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/reprendre-un-hote-docker/#passer-lépreuve) |

### Industrialise the delivery chain

| Lab (id) | Title | Level | Certif | Runtime | Companion guide |
|---|---|---|---|---|---|
| `ci-tester-une-stack-compose` | Make a CI job really test a Compose stack | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/en/docs/docker/automate-build-tests-and-publication-of-an-image/#practice) |
| `compose-dans-une-ci` | Run Compose as a reproducible local CI job | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/cicd-images/#mettre-en-pratique) |
| `image-scan-de-vulnerabilites` | Gate an image using dated, real offline vulnerability scans | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/supply-chain-images/#mettre-en-pratique) |
| `images-signature-identite` | Verify a container archive signature and its approved signer identity | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurisation/supply-chain-images/#mettre-en-pratique) |
| `capstone-chaine-complete` | Deliver and recover an isolated application end to end | c6 | - | 2 VMs | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/4-reprendre-un-service-inconnu/#passer-lépreuve) |
| `epreuve-durcir-sans-casser` | Harden a service without breaking it | c6 | - | 1 VM | [guide](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/epreuves/durcir-sans-casser/#passer-lépreuve) |

_102 labs, table generated by `scripts/gen_catalog.py`._
<!-- LABS:END -->

## Where this catalogue stands

It is under construction. `ROADMAP.md` holds the full backlog, organised by
skill and in waves, `COVERAGE.md` the matrix of the blog's guides, and
`AUDIT.md` what the rebuild kept from the former repository and what it threw
away.

`validation-labs.json` holds each lab's verdict: a lab appears there only once
it has been played in both directions, scoring zero before the work and full
marks after.

## Contributing

- Contributing: see [CONTRIBUTING](./CONTRIBUTING.md).
- Conduct: [Code of Conduct](./CODE_OF_CONDUCT.md) · Security: [SECURITY](./SECURITY.md).
- What changed, and when: [CHANGELOG](./CHANGELOG.md).
- What changed before this catalogue: see below.

This catalogue supersedes
[containers-training](https://github.com/stephrobert/containers-training), which
stays in place: its five hands-on guides remain readable there, and their
substance is carried over here as measured labs.

## License

See [`LICENSE`](./LICENSE) (CC BY 4.0).
