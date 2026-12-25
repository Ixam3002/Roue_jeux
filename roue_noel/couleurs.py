"""Couleurs communes à l'interface (sans Qt)."""

from __future__ import annotations

ROUGE, SAPIN, OR, NEIGE, ENCRE = "#C8172F", "#1B7F47", "#F2C14E", "#F7FBFF", "#3A2310"
AMBRE, GRIS = "#C2600C", "#51617A"

# Une couleur par joueur, dans l'ordre de passage (16 différentes)
JOUEURS = [
    "#C8172F", "#2563C9", "#1B7F47", "#7E45C4",    # rouge, bleu, sapin, violet
    "#EE7A14", "#0F9AA0", "#E2508F", "#D9A213",    # orange, turquoise, rose, or
    "#3D51A8", "#69A82A", "#9A6238", "#58B7E8",    # nuit, pomme, cannelle, glace
    "#8E1F42", "#8D99AB", "#5A5A70", "#F2877A",    # bordeaux, argent, charbon, corail
]

# Dégradé de l'élan : vert -> jaune -> orange -> rouge
ETAPES_JAUGE = ((0.0, "#2E9D3A"), (0.35, "#F2C14E"), (0.7, "#F57C00"), (1.0, "#C1121F"))


def couleur_joueur(numero: int) -> str:
    return JOUEURS[numero % len(JOUEURS)]


def melanger(couleur: str, autre: str, part: float) -> str:
    """Mélange deux couleurs « #rrggbb » (part = proportion de la seconde)."""
    return "#" + "".join(
        f"{round(int(couleur[i:i+2], 16) * (1 - part) + int(autre[i:i+2], 16) * part):02x}"
        for i in (1, 3, 5))


def couleur_jauge(progression: float) -> str:
    """Couleur de la barre d'élan, en dégradé continu selon la progression (0 à 1)."""
    progression = max(0.0, min(progression, 1.0))
    for (p0, c0), (p1, c1) in zip(ETAPES_JAUGE, ETAPES_JAUGE[1:]):
        if progression <= p1:
            return melanger(c0, c1, (progression - p0) / (p1 - p0))
    return ETAPES_JAUGE[-1][1].lower()
