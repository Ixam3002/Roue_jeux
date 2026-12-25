"""Banque de questions de culture générale : donnees/questions.json."""

import json
from pathlib import Path

from roue_noel.chemins import DONNEES
from roue_noel.tirage import Historique

FICHIER = DONNEES / "questions.json"


class BanqueQuestions:
    def __init__(self, historique: Historique, fichier: Path = FICHIER):
        self.historique = historique
        self.questions = json.loads(Path(fichier).read_text(encoding="utf-8"))

    def tirage_question(self, niveau: str) -> tuple[str, str, str]:
        """Renvoie (thème, question, réponse) pour le niveau demandé, sans répétition."""
        du_niveau = {q["question"]: q for q in self.questions if q["niveau"] == niveau}
        if not du_niveau:
            raise ValueError(f"Aucune question de niveau « {niveau} ».")
        choisie = du_niveau[self.historique.tirer(f"questions_{niveau}", list(du_niveau))]
        return choisie["theme"], choisie["question"], choisie["reponse"]
