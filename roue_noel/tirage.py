"""Tirage au sort sans répétition, mémorisé dans un fichier JSON (comme le quizz musique).

Un élément déjà tiré n'est plus proposé tant que tous les autres n'ont pas été tirés,
même après avoir fermé le jeu.
"""

import json
import random
from pathlib import Path

from roue_noel.chemins import DONNEES

FICHIER_HISTORIQUE = DONNEES / "historique.json"


class Historique:
    """Mémorise, par banque (« enigmes », « questions »…), ce qui a déjà été tiré."""

    def __init__(self, fichier: Path | None = FICHIER_HISTORIQUE):
        self.fichier = Path(fichier) if fichier else None
        self.tires: dict[str, set[str]] = {}
        if self.fichier and self.fichier.exists():
            try:
                brut = json.loads(self.fichier.read_text(encoding="utf-8"))
                self.tires = {cle: set(valeurs) for cle, valeurs in brut.items()}
            except (OSError, ValueError, AttributeError):
                self.tires = {}

    def tirer(self, banque: str, candidats: list[str]) -> str:
        """Renvoie un candidat au hasard parmi ceux jamais tirés ; recommence quand tout est passé."""
        if not candidats:
            raise ValueError("Aucun candidat à tirer.")
        deja = self.tires.setdefault(banque, set())
        libres = [c for c in candidats if c not in deja]
        if not libres:
            deja.difference_update(candidats)
            libres = list(candidats)
        choix = random.choice(libres)
        deja.add(choix)
        self.sauver()
        return choix

    def sauver(self) -> None:
        if not self.fichier:
            return
        try:
            self.fichier.parent.mkdir(parents=True, exist_ok=True)
            contenu = {cle: sorted(valeurs) for cle, valeurs in self.tires.items()}
            self.fichier.write_text(json.dumps(contenu, ensure_ascii=False, indent=1), encoding="utf-8")
        except OSError:
            pass            # pas grave : on perd juste la mémoire entre deux parties

    def export(self) -> dict[str, list[str]]:
        return {cle: sorted(valeurs) for cle, valeurs in self.tires.items()}

    def importer(self, donnees: dict[str, list[str]]) -> None:
        self.tires = {cle: set(valeurs) for cle, valeurs in donnees.items()}
