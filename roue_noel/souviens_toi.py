"""Mini-jeu « Souviens-toi » : trois personnages de Noël, puis une question sur la scène."""

from __future__ import annotations

import random
from dataclasses import dataclass

# clé : nom avec article (pour les questions)
PERSONNAGES = {
    "lutin": "le lutin", "renne": "le renne", "pere_noel": "le Père Noël",
    "bonhomme_neige": "le bonhomme de neige", "pingouin": "le pingouin",
    "pain_epice": "le bonhomme en pain d'épice", "casse_noisette": "le casse-noisette",
}
# nom : couleur
COULEURS = {"rouge": "#D62828", "vert": "#2E9D3A", "bleu": "#1E5FD8", "jaune": "#F9C80E",
            "violet": "#8E44AD", "orange": "#F57C00", "rose": "#EC6AA5"}
VETEMENTS = {"bonnet": "le bonnet", "écharpe": "l'écharpe", "manteau": "le manteau"}
# posture : (« qui … ? », « … » dans la phrase)
POSTURES = {
    "coucou": "faisait coucou",
    "bras_leves": "avait les deux bras en l'air",
    "bras_baisses": "avait les bras le long du corps",
    "penche": "était penché sur le côté",
    "saute": "sautait",
}
FEMININ = {"vert": "verte", "bleu": "bleue", "violet": "violette"}
POSITIONS = ("à gauche", "au milieu", "à droite")
NOMBRE = 3


def de(nom: str) -> str:
    """« le lutin » → « du lutin » ; « le Père Noël » → « du Père Noël »."""
    return "du " + nom[3:] if nom.startswith("le ") else "de " + nom


def accorder(couleur: str, vetement: str) -> str:
    """« vert » → « verte » pour l'écharpe."""
    return FEMININ.get(couleur, couleur) if vetement == "écharpe" else couleur


@dataclass(frozen=True)
class Personnage:
    espece: str
    bonnet: str
    echarpe: str
    manteau: str
    posture: str

    def couleur(self, vetement: str) -> str:
        return {"bonnet": self.bonnet, "écharpe": self.echarpe, "manteau": self.manteau}[vetement]


@dataclass(frozen=True)
class Question:
    enonce: str
    reponse: str


def generer_scene() -> list[Personnage]:
    """Trois personnages différents, avec trois postures différentes, de gauche à droite."""
    especes = random.sample(list(PERSONNAGES), NOMBRE)
    postures = random.sample(list(POSTURES), NOMBRE)
    return [Personnage(e, random.choice(list(COULEURS)), random.choice(list(COULEURS)),
                       random.choice(list(COULEURS)), p)
            for e, p in zip(especes, postures)]


def poser_question(scene: list[Personnage]) -> Question:
    """Une question tirée au hasard, toujours avec une seule bonne réponse."""
    genres = ["couleur", "posture", "position"]
    # « Qui portait <vêtement> <couleur> ? » seulement si la couleur est unique dans la scène
    uniques = [(v, c) for v in VETEMENTS for c in COULEURS
               if sum(p.couleur(v) == c for p in scene) == 1]
    if uniques:
        genres.append("porteur")
    genre = random.choice(genres)

    if genre == "couleur":
        perso, vetement = random.choice(scene), random.choice(list(VETEMENTS))
        return Question(f"De quelle couleur était {VETEMENTS[vetement]} {de(PERSONNAGES[perso.espece])} ?",
                        accorder(perso.couleur(vetement), vetement))
    if genre == "posture":
        perso = random.choice(scene)
        return Question(f"Quel personnage {POSTURES[perso.posture]} ?", PERSONNAGES[perso.espece])
    if genre == "position":
        index = random.randrange(NOMBRE)
        return Question(f"Quel personnage était {POSITIONS[index]} ?", PERSONNAGES[scene[index].espece])
    vetement, couleur = random.choice(uniques)
    porteur = next(p for p in scene if p.couleur(vetement) == couleur)
    return Question(f"Quel personnage portait {VETEMENTS[vetement]} {accorder(couleur, vetement)} ?",
                    PERSONNAGES[porteur.espece])
