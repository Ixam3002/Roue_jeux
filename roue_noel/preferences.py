"""Préférences de l'ordinateur (plein écran…), gardées d'un lancement à l'autre."""

from __future__ import annotations

import json
from pathlib import Path

from roue_noel.chemins import RACINE

FICHIER = RACINE / "preferences.json"
DEFAUT = {"plein_ecran": True}


def lire(fichier: Path = FICHIER) -> dict:
    try:
        lues = json.loads(Path(fichier).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lues = {}
    return {cle: lues[cle] if isinstance(lues, dict) and isinstance(lues.get(cle), type(valeur)) else valeur
            for cle, valeur in DEFAUT.items()}


def ecrire(preferences: dict, fichier: Path = FICHIER) -> None:
    try:
        Path(fichier).write_text(json.dumps(preferences, indent=1), encoding="utf-8")
    except OSError:
        pass            # tant pis : on retrouvera le réglage par défaut
