"""Un lab qui évalue porte au moins quatre contrôles.

La règle (décidée par le propriétaire du site le 2026-12-01) : un `challenge`
ou un `capstone`, épreuves comprises, porte au moins QUATRE contrôles pour
attribuer des points. Un contrôle est un test distinct de `dsoxlab check` :
un test, un état. Un cas paramétré compte pour un contrôle par valeur, comme
pytest et dsoxlab le comptent.

Les labs guidés (`lab_type: lab`) ne sont pas concernés : ils n'évaluent pas.

Le compte vient de `pytest --collect-only`, qui ne lance rien : il tourne en
CI sans machine du lab.
"""

from __future__ import annotations

import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
LABS = REPO / "labs"
MINIMUM = 4
TYPES_QUI_EVALUENT = {"challenge", "capstone"}


def _tests_collectes() -> Counter[str]:
    """Nombre de tests collectés par répertoire de lab."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
         str(LABS)],
        cwd=REPO, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, f"La collecte des labs a échoué :\n{proc.stdout[-2000:]}"
    compte: Counter[str] = Counter()
    for ligne in proc.stdout.splitlines():
        if "::" in ligne and ligne.startswith("labs/"):
            compte[ligne.split("/")[1]] += 1
    return compte


def _labs_qui_evaluent() -> list[str]:
    retenus = []
    for fichier in sorted(LABS.glob("*/lab.yaml")):
        donnees = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
        if donnees.get("lab_type", "lab") in TYPES_QUI_EVALUENT:
            retenus.append(fichier.parent.name)
    return retenus


def test_chaque_lab_qui_evalue_porte_au_moins_quatre_controles() -> None:
    compte = _tests_collectes()
    evaluent = _labs_qui_evaluent()
    assert evaluent, "Aucun challenge ni capstone trouvé : le test ne mesure rien."
    trop_peu = {lab: compte[lab] for lab in evaluent if compte[lab] < MINIMUM}
    assert not trop_peu, (
        f"Ces labs évaluent avec moins de {MINIMUM} contrôles (tests collectés) : "
        f"{trop_peu}. Découper un test qui prouve plusieurs états, un état par test."
    )
