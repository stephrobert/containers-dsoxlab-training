"""Prove a hub reaches two services that can reach neither each other nor the outside."""

from __future__ import annotations

import json
import secrets
import shlex

import pytest

from conftest import lab_host, message

PROJECT = "dsoxlab-isolation-reseau"
COMPOSE = "/opt/lab-compose-net/compose.yaml"
URL = "http://127.0.0.1:18088/cgi-bin/{}"
INTERNES = ("stock", "tarifs")


@pytest.fixture
def host():
    return lab_host("docker.lab")


def _valeurs(host):
    return json.loads(host.file("/root/.lab-compose-net.json").content_string)


def _services(host):
    found = host.run("docker ps -aq --filter %s", f"label=com.docker.compose.project={PROJECT}")
    assert found.rc == 0 and len(found.stdout.split()) == 3, message(
        en="Start exactly three Compose services in project dsoxlab-isolation-reseau.",
        fr="Démarrez exactement trois services Compose dans le projet dsoxlab-isolation-reseau.",
    )
    result = host.run(shlex.join(["docker", "inspect", *found.stdout.split()]))
    assert result.rc == 0, message(
        en="Cannot inspect the project's containers.",
        fr="Impossible d'inspecter les conteneurs du projet.",
    )
    services = {c["Config"]["Labels"].get("com.docker.compose.service"): c for c in json.loads(result.stdout)}
    assert set(services) == {"guichet", *INTERNES} and all(c["State"]["Running"] for c in services.values()), message(
        en="The guichet, stock and tarifs services must all be running.",
        fr="Les services guichet, stock et tarifs doivent tous être démarrés.",
    )
    for name, container in services.items():
        image = host.run("docker image inspect %s", f"dsoxlab-compose-net:{name}")
        assert image.rc == 0, message(
            en=f"The supplied image for {name} must exist.",
            fr=f"L'image fournie pour {name} doit exister.",
        )
        original = json.loads(image.stdout)[0]
        assert container["Image"] == original["Id"] and not container["Mounts"] and all(
            # Docker 29 OMET les cles vides de `Config` dans `docker image inspect` :
            # une image sans entrypoint ne porte plus de cle `Entrypoint`. On
            # interroge donc le dictionnaire par `.get`, ce qui fait se valoir deux
            # absences sans rien relacher du controle : une surcharge reste un ecart.
            container["Config"].get(key) == original["Config"].get(key) for key in ("Cmd", "Entrypoint")
        ) and not container["HostConfig"]["Privileged"] and not container["HostConfig"]["CapAdd"], message(
            en=f"Keep {name}'s supplied image and command without mounts, extra capabilities or privileged mode.",
            fr=f"Gardez l'image et la commande de {name} sans montages, capacités supplémentaires ni mode privilégié.",
        )
    return services


def _reponse(host, chemin, attendu):
    result = host.run(
        "curl --noproxy '*' -fsS --retry 10 --retry-connrefused --retry-delay 1 --max-time 3 %s",
        URL.format(chemin),
    )
    assert result.rc == 0 and result.stdout.strip() == attendu, message(
        en=f"http://127.0.0.1:18088/cgi-bin/{chemin} must relay the live {chemin} value: "
           f"{result.stdout.strip()[-120:]} {result.stderr.strip()[-300:]}",
        fr=f"http://127.0.0.1:18088/cgi-bin/{chemin} doit relayer la valeur actuelle de {chemin} : "
           f"{result.stdout.strip()[-120:]} {result.stderr.strip()[-300:]}",
    )


def _ecrire(host, conteneur, valeur):
    return host.run("docker exec %s sh -c %s", conteneur["Id"], f"printf '%s\\n' {shlex.quote(valeur)} > /www/value.txt")


def _ip(conteneur):
    return next(iter(conteneur["NetworkSettings"]["Networks"].values()))["IPAddress"]


def _voisins_isoles(host, services):
    """stock et tarifs ne se joignent pas, et le guichet, lui, joint les deux."""
    valeurs = _valeurs(host)
    for nom in INTERNES:
        temoin = host.run("docker exec %s wget -T 3 -qO- %s", services["guichet"]["Id"], f"http://{nom}:8080/value.txt")
        assert temoin.rc == 0 and temoin.stdout.strip() == valeurs[nom], message(
            en=f"guichet must reach {nom} before the isolation trial means anything.",
            fr=f"guichet doit joindre {nom} avant que l'essai d'isolement veuille dire quelque chose.",
        )
    for source, cible in (("stock", "tarifs"), ("tarifs", "stock")):
        ip = _ip(services[cible])
        assert ip, message(
            en=f"The {cible} container must have a bridge IP address.",
            fr=f"Le conteneur {cible} doit avoir une adresse IP de bridge.",
        )
        for url in (f"http://{cible}:8080/value.txt", f"http://{ip}:8080/value.txt"):
            refus = host.run("docker exec %s wget -T 2 -qO- %s", services[source]["Id"], url)
            assert refus.rc != 0, message(
                en=f"{source} must not reach {cible}, neither by name nor by IP ({url} answered).",
                fr=f"{source} ne doit pas joindre {cible}, ni par son nom ni par son IP ({url} a répondu).",
            )


def test_le_guichet_relaie_les_deux_valeurs_a_jour(host):
    services = _services(host)
    valeurs = _valeurs(host)
    neuves = {nom: f"{nom}-{secrets.token_hex(16)}" for nom in INTERNES}
    try:
        for nom in INTERNES:
            assert _ecrire(host, services[nom], neuves[nom]).rc == 0, message(
                en=f"Cannot change the {nom} value for the relay trial.",
                fr=f"Impossible de changer la valeur de {nom} pour l'essai de relais.",
            )
            _reponse(host, nom, neuves[nom])
    finally:
        for nom in INTERNES:
            assert _ecrire(host, services[nom], valeurs[nom]).rc == 0, message(
                en=f"Cannot restore the {nom} value after the trial.",
                fr=f"Impossible de restaurer la valeur de {nom} après l'essai.",
            )


def test_stock_et_tarifs_ont_chacun_leur_reseau_interne(host):
    services = _services(host)
    reseaux = {nom: set(c["NetworkSettings"]["Networks"]) for nom, c in services.items()}
    assert len(reseaux["stock"]) == len(reseaux["tarifs"]) == 1 and not (reseaux["stock"] & reseaux["tarifs"]), message(
        en="stock and tarifs must each join exactly one network, and not the same one.",
        fr="stock et tarifs doivent rejoindre chacun un seul réseau, et pas le même.",
    )
    assert reseaux["stock"] | reseaux["tarifs"] <= reseaux["guichet"], message(
        en="guichet must join the network of stock and the network of tarifs.",
        fr="guichet doit rejoindre le réseau de stock et celui de tarifs.",
    )
    inspectes = host.run(shlex.join(["docker", "network", "inspect", *sorted(reseaux["guichet"])]))
    assert inspectes.rc == 0, message(
        en="Cannot inspect guichet's networks.",
        fr="Impossible d'inspecter les réseaux de guichet.",
    )
    details = {n["Name"]: n for n in json.loads(inspectes.stdout)}
    assert all(n["Driver"] == "bridge" and n["Labels"].get("com.docker.compose.project") == PROJECT for n in details.values()), message(
        en="Every network must be a bridge network managed by this Compose project.",
        fr="Chaque réseau doit être un bridge géré par ce projet Compose.",
    )
    assert all(details[r]["Internal"] for r in reseaux["stock"] | reseaux["tarifs"]), message(
        en="The networks of stock and tarifs must be internal.",
        fr="Les réseaux de stock et de tarifs doivent être internes.",
    )
    autres = reseaux["guichet"] - reseaux["stock"] - reseaux["tarifs"]
    assert len(autres) <= 1 and not any(details[r]["Internal"] for r in autres), message(
        en="guichet may join one more network only, a non-internal one, that neither stock nor tarifs joins.",
        fr="guichet ne peut rejoindre qu'un réseau de plus, non interne, que ni stock ni tarifs ne rejoint.",
    )


def test_seul_le_guichet_publie_un_port(host):
    services = _services(host)
    assert services["guichet"]["HostConfig"]["PortBindings"] == {
        "8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "18088"}],
    }, message(
        en="Publish guichet's port 8080 on 127.0.0.1:18088, and nothing else.",
        fr="Publiez le port 8080 de guichet sur 127.0.0.1:18088, et rien d'autre.",
    )
    assert all(not services[nom]["HostConfig"]["PortBindings"] for nom in INTERNES), message(
        en="Neither stock nor tarifs may publish a host port.",
        fr="Ni stock ni tarifs ne doit publier de port sur l'hôte.",
    )
    # `PortBindings` garde un port déclaré même quand Docker ne le publie pas,
    # ce qui arrive à un service dont tous les réseaux sont internes (mesuré
    # sur Docker 29.9.2). Seule une réponse prouve la publication.
    _reponse(host, "stock", _valeurs(host)["stock"])


def test_stock_et_tarifs_ne_se_joignent_pas(host):
    _voisins_isoles(host, _services(host))


def test_stock_et_tarifs_n_ont_aucune_sortie(host):
    services = _services(host)
    temoin = host.run("docker exec %s ip route", services["guichet"]["Id"])
    assert temoin.rc == 0 and "default" in temoin.stdout, message(
        en="guichet must keep a default route, so that its port can be published.",
        fr="guichet doit garder une route par défaut, pour que son port puisse être publié.",
    )
    for nom in INTERNES:
        routes = host.run("docker exec %s ip route", services[nom]["Id"])
        assert routes.rc == 0 and "default" not in routes.stdout, message(
            en=f"{nom} must have no way out of the machine, yet it has a default route: {routes.stdout.strip()}",
            fr=f"{nom} ne doit avoir aucune sortie hors de la machine, or il a une route par défaut : {routes.stdout.strip()}",
        )


def test_l_isolement_tient_apres_recreation(host):
    avant = _services(host)
    assert host.file(COMPOSE).is_file, message(
        en=f"Write the reusable declaration at {COMPOSE}.",
        fr=f"Écrivez la déclaration réutilisable dans {COMPOSE}.",
    )
    recree = host.run("docker compose -p %s -f %s up -d --force-recreate --no-build --pull never", PROJECT, COMPOSE)
    assert recree.rc == 0, message(
        en=f"Compose recreation must succeed: {recree.stderr[-600:]}",
        fr=f"La recréation Compose doit réussir : {recree.stderr[-600:]}",
    )
    apres = _services(host)
    assert all(avant[nom]["Id"] != apres[nom]["Id"] for nom in avant), message(
        en="Recreate all three services from the declaration.",
        fr="Recréez les trois services depuis la déclaration.",
    )
    _voisins_isoles(host, apres)
    _reponse(host, "tarifs", _valeurs(host)["tarifs"])
