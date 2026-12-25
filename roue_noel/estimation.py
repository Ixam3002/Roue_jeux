"""Jeu « Estimation » : deviner une distance ou un poids ; le plus proche gagne (sans affichage)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from roue_noel.chemins import DONNEES
from roue_noel.tirage import Historique

FICHIER = DONNEES / "estimations.json"


def charger(fichier: Path = FICHIER) -> list[dict]:
    return json.loads(Path(fichier).read_text(encoding="utf-8"))


def tirer(banque: list[dict], historique: Historique) -> dict:
    """Une estimation au hasard, sans répétition."""
    par_question = {e["question"]: e for e in banque}
    return par_question[historique.tirer("estimations", list(par_question))]


def lire_nombre(texte: str | None) -> float | None:
    """« 1 200 », « 1,5 », « 12 km » → nombre ; None si on ne comprend pas."""
    if texte is None:
        return None
    nettoye = texte.replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace(",", ".")
    trouve = re.match(r"^-?\d+(\.\d+)?", nettoye)
    return float(trouve.group()) if trouve else None


def formater(valeur: float, unite: str = "") -> str:
    texte = f"{valeur:,.2f}".rstrip("0").rstrip(".").replace(",", " ")
    return f"{texte} {unite}".strip()


def classer(valeur_reelle: float, estimations: dict) -> list[tuple[int, object, float]]:
    """Classe les joueurs du plus proche au plus éloigné.

    Renvoie [(place, joueur, écart)] ; deux écarts égaux partagent la même place (0 = premier).
    """
    tries = sorted(estimations.items(), key=lambda item: abs(item[1] - valeur_reelle))
    resultat, place, precedent = [], 0, None
    for rang, (joueur, estimation) in enumerate(tries):
        ecart = abs(estimation - valeur_reelle)
        if precedent is None or ecart != precedent:
            place = rang
        resultat.append((place, joueur, ecart))
        precedent = ecart
    return resultat
