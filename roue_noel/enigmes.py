"""Banque d'énigmes (phrases à deviner) : donnees/enigmes.json."""

import json
from pathlib import Path

from roue_noel.chemins import DONNEES
from roue_noel.tirage import Historique

FICHIER = DONNEES / "enigmes.json"
MIN_LONGUEUR = 20       # une phrase trop courte est trop facile


def charger(fichier: Path = FICHIER) -> list[dict]:
    """Liste de {"theme": ..., "phrase": ...}."""
    return json.loads(Path(fichier).read_text(encoding="utf-8"))


def enigme_alea(banque: list[dict], historique: Historique,
                min_longueur: int = MIN_LONGUEUR) -> tuple[str, str]:
    """Tire une phrase au hasard (chaque phrase a la même chance, quel que soit son thème)."""
    valides = [e for e in banque if len(e["phrase"]) >= min_longueur] or banque
    par_phrase = {e["phrase"]: e["theme"] for e in valides}
    phrase = historique.tirer("enigmes", list(par_phrase))
    return par_phrase[phrase], phrase
