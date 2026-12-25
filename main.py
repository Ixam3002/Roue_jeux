"""Point d'entrée du jeu : python main.py."""

import sys

from PySide6.QtWidgets import QApplication

from roue_noel import sauvegarde
from roue_noel.dialogues import Dialogue, demander_joueurs
from roue_noel.jeu import Jeu
from roue_noel.lecture_sons import sons


def main():
    app = QApplication(sys.argv)
    sons.demarrer_musique()

    etat = sauvegarde.lire()
    if etat and not Dialogue.choix(
            None, "Partie en cours",
            f"Une partie sauvegardée existe :\n{sauvegarde.resume(etat)}",
            [("Reprendre", True), ("Nouvelle partie", False)], "traineau"):
        etat = None
    if etat:
        jeu = Jeu(etat=etat)
    else:
        noms = demander_joueurs()
        if noms is None:
            return
        sauvegarde.supprimer()
        jeu = Jeu(noms)

    jeu.interface.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
