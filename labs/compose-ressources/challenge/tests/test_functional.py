"""Deux services, deux budgets : le traitement borné, le guichet libre en CPU.

Chaque contrôle lit ce que le NOYAU applique (`/sys/fs/cgroup` dans le
conteneur), pas seulement la déclaration. Avant le travail, la stack tourne sans
aucune limite : chaque contrôle échoue.
"""

from __future__ import annotations

import json
import shlex

import pytest

from conftest import lab_host, message

PROJECT = "dsoxlab-ressources"
COMPOSE = "/opt/lab-compose-resources/compose.yaml"
IMAGE = "alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a"
MIB = 1024 * 1024


@pytest.fixture
def host():
    return lab_host("docker.lab")


def _services(host):
    found = host.run("docker ps -aq --filter %s", f"label=com.docker.compose.project={PROJECT}")
    assert found.rc == 0 and len(found.stdout.split()) == 2, message(
        en="Keep exactly the two services guichet and traitement in project dsoxlab-ressources.",
        fr="Gardez exactement les deux services guichet et traitement dans le projet dsoxlab-ressources.",
    )
    result = host.run(shlex.join(["docker", "inspect", *found.stdout.split()]))
    image = host.run("docker image inspect %s --format %s", IMAGE, "{{.Id}}")
    assert result.rc == image.rc == 0, message(
        en="Cannot inspect the services and the supplied image.",
        fr="Impossible d'inspecter les services et l'image fournie.",
    )
    services = {c["Config"]["Labels"].get("com.docker.compose.service"): c for c in json.loads(result.stdout)}
    assert set(services) == {"guichet", "traitement"}, message(
        en="Name the services guichet and traitement.",
        fr="Nommez les services guichet et traitement.",
    )
    for name, c in services.items():
        assert c["State"]["Running"] and c["Image"] == image.stdout.strip() and c["Config"]["Cmd"] == ["sleep", "infinity"] and not c["Mounts"] and not c["HostConfig"]["Privileged"] and not c["HostConfig"]["CapAdd"] and c["HostConfig"]["CgroupnsMode"] == "private", message(
            en=f"Keep {name} running with the supplied image and command, without mounts, privileges or host cgroup namespace.",
            fr=f"Gardez {name} démarré avec l'image et la commande fournies, sans montages, privilèges ni namespace cgroup hôte.",
        )
    return services


def _cgroup(host, container, name):
    result = host.run("docker exec %s cat %s", container["Id"], f"/sys/fs/cgroup/{name}")
    assert result.rc == 0, message(
        en=f"Cannot read the effective cgroup v2 control {name}.",
        fr=f"Impossible de lire le contrôle cgroup v2 effectif {name}.",
    )
    return result.stdout.strip()


def _memoire_et_processus(host, traitement):
    assert traitement["HostConfig"]["Memory"] == 192 * MIB and _cgroup(host, traitement, "memory.max") == str(192 * MIB), message(
        en="traitement needs a 192 MiB hard memory limit, in Docker and in the cgroup.",
        fr="traitement doit avoir une limite mémoire dure de 192 Mio, dans Docker et dans le cgroup.",
    )
    assert traitement["HostConfig"]["PidsLimit"] == 32 and _cgroup(host, traitement, "pids.max") == "32", message(
        en="traitement needs a 32-process limit, in Docker and in the cgroup.",
        fr="traitement doit avoir une limite de 32 processus, dans Docker et dans le cgroup.",
    )


def _quota(host, traitement):
    cpu = _cgroup(host, traitement, "cpu.max").split()
    assert len(cpu) == 2 and cpu[0] != "max" and int(cpu[0]) * 4 == int(cpu[1]), message(
        en="traitement needs a CPU quota of a quarter of a core, not a relative weight.",
        fr="traitement doit avoir un quota CPU d'un quart de cœur, pas un poids relatif.",
    )


def _guichet(host, guichet):
    assert guichet["HostConfig"]["Memory"] == 96 * MIB and _cgroup(host, guichet, "memory.max") == str(96 * MIB), message(
        en="guichet needs a 96 MiB hard memory limit, in Docker and in the cgroup.",
        fr="guichet doit avoir une limite mémoire dure de 96 Mio, dans Docker et dans le cgroup.",
    )
    assert _cgroup(host, guichet, "cpu.max").split()[0] == "max", message(
        en="guichet must keep the whole processor: no CPU quota on it.",
        fr="guichet doit garder tout le processeur : aucun quota CPU sur lui.",
    )


def test_traitement_tient_dans_sa_memoire_et_ses_processus(host):
    _memoire_et_processus(host, _services(host)["traitement"])


def test_le_quota_du_traitement_bride_une_charge_reelle(host):
    traitement = _services(host)["traitement"]
    _quota(host, traitement)
    avant = dict(line.split() for line in _cgroup(host, traitement, "cpu.stat").splitlines())
    essai = host.run("docker exec %s timeout 3 sh -c %s", traitement["Id"], "while :; do :; done")
    assert essai.rc == 143, message(
        en="The bounded three-second CPU trial must stop on its timeout.",
        fr="L'essai CPU borné à trois secondes doit s'arrêter sur son délai.",
    )
    apres = dict(line.split() for line in _cgroup(host, traitement, "cpu.stat").splitlines())
    assert int(apres["nr_throttled"]) > int(avant["nr_throttled"]), message(
        en="The cgroup must report real CPU throttling of traitement during the trial.",
        fr="Le cgroup doit signaler un bridage CPU réel de traitement pendant l'essai.",
    )


def test_le_guichet_garde_tout_le_processeur_et_borne_sa_memoire(host):
    _guichet(host, _services(host)["guichet"])


def test_les_budgets_survivent_a_la_recreation(host):
    avant = _services(host)
    _memoire_et_processus(host, avant["traitement"])
    _quota(host, avant["traitement"])
    _guichet(host, avant["guichet"])
    result = host.run("docker compose -p %s -f %s up -d --force-recreate --no-build --pull never", PROJECT, COMPOSE)
    assert result.rc == 0, message(
        en=f"Recreation from the declaration must succeed: {result.stderr[-500:]}",
        fr=f"La recréation depuis la déclaration doit réussir : {result.stderr[-500:]}",
    )
    apres = _services(host)
    assert all(avant[n]["Id"] != apres[n]["Id"] for n in avant), message(
        en="Compose must replace both containers, not keep manually limited ones.",
        fr="Compose doit remplacer les deux conteneurs, pas garder des conteneurs limités à la main.",
    )
    _memoire_et_processus(host, apres["traitement"])
    _quota(host, apres["traitement"])
    _guichet(host, apres["guichet"])
