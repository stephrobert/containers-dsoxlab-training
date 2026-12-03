"""Tests fonctionnels du lab compose-profils-et-variantes : quatre contrôles.

CHAQUE CONTRÔLE PORTE SUR CE QUE L'APPRENANT A ÉCRIT. Le fichier de base pose
`PALIER=base` et ne publie aucun port : une variante vide, ou le fichier de base
seul, ne donne ni la bonne réponse ni le bon port. Le service optionnel
`sauvegarde` n'existe que si l'apprenant l'a écrit.

LA RECETTE SE LANCE DANS UN PROJET À PART, et elle est retirée dans un
`finally` : elle ne doit pas remplacer la production, qui est l'état final noté.
"""

from __future__ import annotations

import json

import pytest
import yaml

from conftest import lab_host, message

ATELIER = "/opt/lab-variantes"
RELEVE = "/root/.lab-variantes.json"
BASE = f"{ATELIER}/compose.yaml"
RECETTE = f"{ATELIER}/compose.recette.yaml"
PRODUCTION = f"{ATELIER}/compose.production.yaml"
PROJET = "dsoxlab-variantes"
PROJET_RECETTE = "dsoxlab-variantes-recette"
PORT_RECETTE = 18085
PORT_PRODUCTION = 18086

TARGET_HOST = "docker.lab"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _releve(host) -> dict:
    res = host.run("cat %s", RELEVE)
    if res.rc != 0:
        pytest.fail(message(
            en=f"{RELEVE} is missing: the setup did not finish",
            fr=f"{RELEVE} est absent : le setup n'a pas abouti",
        ))
    return json.loads(res.stdout)


def _fichier(host, chemin: str) -> str:
    f = host.file(chemin)
    if not f.exists:
        pytest.fail(message(
            en=f"{chemin} is missing: the mission asks you to write it.",
            fr=f"{chemin} est absent : la mission demande de l'écrire.",
        ))
    return f.content_string


def _config(host, fichiers: list[str], profils: list[str] | None = None) -> dict:
    """La configuration EFFECTIVE de `-f base -f variante`.

    Les chemins et profils sont des constantes du lab : ils sont écrits dans la
    commande, parce que testinfra échapperait une liste passée par `%s` comme un
    seul argument.
    """
    options = " ".join(f"-f {f}" for f in fichiers)
    profil = " ".join(f"--profile {p}" for p in (profils or []))
    res = host.run(f"cd {ATELIER} && docker compose -p {PROJET} {profil} {options} config --format json")
    if res.rc != 0:
        pytest.fail(message(
            en=f"Compose cannot resolve {fichiers}: {res.stderr[-400:]}",
            fr=f"Compose ne résout pas {fichiers} : {res.stderr[-400:]}",
        ))
    return json.loads(res.stdout)


def _publie(app: dict) -> set[tuple[str, int, int]]:
    return {
        (p.get("host_ip", ""), int(p.get("published", 0) or 0), int(p.get("target", 0)))
        for p in app.get("ports") or []
    }


def _repond(host, port: int) -> str:
    lu = ""
    for _ in range(10):
        res = host.run("curl --noproxy '*' --silent --max-time 3 http://127.0.0.1:%s/", str(port))
        lu = res.stdout.strip()
        if lu:
            break
        host.run("sleep 1")
    return lu


def test_la_recette_publie_son_port_et_repond_recette(host) -> None:
    _fichier(host, RECETTE)
    app = _config(host, [BASE, RECETTE])["services"]["app"]
    assert app.get("environment", {}).get("PALIER") == "recette", message(
        en="with the recette variant, app must get PALIER=recette.",
        fr="avec la variante de recette, app doit recevoir PALIER=recette.",
    )
    assert ("127.0.0.1", PORT_RECETTE, 8080) in _publie(app), message(
        en=f"with the recette variant, app must publish 8080 on 127.0.0.1:{PORT_RECETTE}.",
        fr=f"avec la variante de recette, app doit publier 8080 sur 127.0.0.1:{PORT_RECETTE}.",
    )
    try:
        up = host.run(f"cd {ATELIER} && docker compose -p {PROJET_RECETTE} -f {BASE} -f {RECETTE} up -d --pull never")
        assert up.rc == 0, message(
            en=f"the recette variant does not start: {up.stderr[-400:]}",
            fr=f"la variante de recette ne démarre pas : {up.stderr[-400:]}",
        )
        lu = _repond(host, PORT_RECETTE)
        assert lu == "palier=recette", message(
            en=f"the recette variant answers `{lu or '(nothing)'}` instead of `palier=recette`.",
            fr=f"la variante de recette répond `{lu or '(rien)'}` au lieu de `palier=recette`.",
        )
    finally:
        host.run(f"cd {ATELIER} && docker compose -p {PROJET_RECETTE} -f {BASE} -f {RECETTE} down --remove-orphans")


def test_la_production_tourne_et_repond_production(host) -> None:
    _fichier(host, PRODUCTION)
    app = _config(host, [BASE, PRODUCTION])["services"]["app"]
    assert app.get("environment", {}).get("PALIER") == "production" and ("127.0.0.1", PORT_PRODUCTION, 8080) in _publie(app), message(
        en=f"with the production variant, app must get PALIER=production and publish 8080 on 127.0.0.1:{PORT_PRODUCTION}.",
        fr=f"avec la variante de production, app doit recevoir PALIER=production et publier 8080 sur 127.0.0.1:{PORT_PRODUCTION}.",
    )
    assert all(port != PORT_RECETTE for _, port, _ in _publie(app)), message(
        en=f"the production variant must not publish the recette port {PORT_RECETTE}.",
        fr=f"la variante de production ne doit pas publier le port de recette {PORT_RECETTE}.",
    )
    found = host.run(
        "docker ps -q --filter %s --filter %s",
        f"label=com.docker.compose.project={PROJET}", "label=com.docker.compose.service=app",
    )
    assert found.rc == 0 and len(found.stdout.split()) == 1, message(
        en=f"the production variant must be running in project {PROJET}.",
        fr=f"la variante de production doit tourner dans le projet {PROJET}.",
    )
    lu = _repond(host, PORT_PRODUCTION)
    assert lu == "palier=production", message(
        en=f"the running service answers `{lu or '(nothing)'}` instead of `palier=production`.",
        fr=f"le service en marche répond `{lu or '(rien)'}` au lieu de `palier=production`.",
    )


def test_la_sauvegarde_n_existe_que_sous_son_profil_en_production(host) -> None:
    _fichier(host, PRODUCTION)
    _fichier(host, RECETTE)
    sans = _config(host, [BASE, PRODUCTION])["services"]
    assert "sauvegarde" not in sans, message(
        en="the sauvegarde service appears without its profile being requested.",
        fr="le service sauvegarde apparaît sans que son profil soit demandé.",
    )
    avec = _config(host, [BASE, PRODUCTION], profils=["sauvegarde"])["services"]
    assert "sauvegarde" in avec, message(
        en="with --profile sauvegarde, the production variant must declare a sauvegarde service.",
        fr="avec --profile sauvegarde, la variante de production doit déclarer un service sauvegarde.",
    )
    assert avec["sauvegarde"].get("image") == avec["app"].get("image"), message(
        en="sauvegarde must use the same image as app.",
        fr="sauvegarde doit utiliser la même image que app.",
    )
    recette = _config(host, [BASE, RECETTE], profils=["sauvegarde"])["services"]
    assert "sauvegarde" not in recette, message(
        en="the sauvegarde service belongs to production only: the recette variant must not declare it.",
        fr="le service sauvegarde appartient à la production seule : la variante de recette ne doit pas le déclarer.",
    )


def test_la_base_reste_intacte_et_les_variantes_la_derivent(host) -> None:
    releve = _releve(host)
    empreinte = host.run("sha256sum %s", BASE)
    assert empreinte.rc == 0 and empreinte.stdout.split()[0] == releve["base_sha256"], message(
        en="the base file has been modified. Derive it, do not edit it.",
        fr="le fichier de base a été modifié. Dérivez-le, ne le modifiez pas.",
    )
    for chemin in (RECETTE, PRODUCTION):
        try:
            variante = yaml.safe_load(_fichier(host, chemin))
        except yaml.YAMLError:
            variante = None
        assert isinstance(variante, dict), message(
            en=f"{chemin} is missing or is not a Compose file.",
            fr=f"{chemin} est absent ou n'est pas un fichier Compose.",
        )
        app = (variante.get("services") or {}).get("app") or {}
        repris = sorted(k for k in ("image", "build", "command", "entrypoint") if k in app)
        assert not repris, message(
            en=f"{chemin} redeclares {repris} on app: a variant only adds what differs from the base.",
            fr=f"{chemin} redéclare {repris} sur app : une variante n'ajoute que ce qui diffère de la base.",
        )
