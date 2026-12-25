"""Mini-jeu Memory : série de formes (colorées ou non) et question sur l'une d'elles."""

from __future__ import annotations

import random
from dataclasses import dataclass

LONGUEUR = 10
FORMES = ("Carré", "Triangle", "Rond", "Étoile", "Cœur", "Croix", "Flèche", "Sapin", "Losange", "Cloche")
NOIR = "#000000"
COULEURS = {"Rouge": "#E53935", "Vert": "#2E9D3A", "Bleu": "#1E5FD8", "Jaune": "#F9C80E",
            "Orange": "#F57C00", "Violet": "#8E44AD", "Rose": "#EC4899"}
TYPES_QUESTION = ("forme", "couleur", "les deux")


@dataclass(frozen=True)
class Element:
    forme: str
    couleur: str | None         # nom de la couleur ; None = tout en noir


@dataclass(frozen=True)
class Question:
    type: str                   # forme, couleur ou les deux
    position: int               # à partir de 1
    enonce: str
    reponse: str


def generer_serie(avec_couleurs: bool, longueur: int = LONGUEUR) -> list[Element]:
    """Deux formes identiques ne se suivent jamais (la série reste lisible)."""
    serie: list[Element] = []
    for _ in range(longueur):
        formes = [f for f in FORMES if not serie or f != serie[-1].forme]
        couleur = random.choice(list(COULEURS)) if avec_couleurs else None
        serie.append(Element(random.choice(formes), couleur))
    return serie


def code_couleur(element: Element) -> str:
    return COULEURS[element.couleur] if element.couleur else NOIR


def poser_question(serie: list[Element], avec_couleurs: bool) -> Question:
    position = random.randint(1, len(serie))
    cible = serie[position - 1]
    type_question = random.choice(TYPES_QUESTION if avec_couleurs else ("forme",))
    if type_question == "forme":
        return Question("forme", position, f"Quelle était la forme en position {position} ?", cible.forme)
    if type_question == "couleur":
        return Question("couleur", position, f"Quelle était la couleur en position {position} ?",
                        cible.couleur or "Noir")
    return Question("les deux", position,
                    f"Quelles étaient la forme et la couleur en position {position} ?",
                    f"{cible.forme} {cible.couleur.lower() if cible.couleur else 'noir'}")
