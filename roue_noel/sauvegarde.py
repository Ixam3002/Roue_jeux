"""Sauvegarde et reprise d'une partie (fichier JSON, sans aucun affichage)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from roue_noel.chemins import RACINE

FICHIER = RACINE / "sauvegarde.json"
VERSION = 1


def ecrire(etat: dict, fichier: Path = FICHIER) -> None:
    """Écrit l'état de façon atomique : un plantage ne laisse pas un fichier à moitié écrit."""
    fichier = Path(fichier)
    temporaire = fichier.with_suffix(".tmp")
    temporaire.write_text(json.dumps({"version": VERSION, **etat}, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    os.replace(temporaire, fichier)


def lire(fichier: Path = FICHIER) -> dict | None:
    """L'état sauvegardé, ou None s'il n'y en a pas (ou s'il est illisible)."""
    try:
        etat = json.loads(Path(fichier).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(etat, dict) or etat.get("version") != VERSION or not etat.get("joueurs"):
        return None
    return etat


def supprimer(fichier: Path = FICHIER) -> None:
    Path(fichier).unlink(missing_ok=True)


def resume(etat: dict) -> str:
    """Une ligne pour proposer de reprendre la partie."""
    noms = ", ".join(j["nom"] for j in etat["joueurs"])
    return f"Manche {etat['manche']}, tour {etat['tour']} — {noms}"
