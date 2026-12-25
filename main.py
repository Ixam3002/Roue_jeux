"""Point d'entrée du jeu : python main.py."""

import argparse
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from roue_noel import sauvegarde
from roue_noel.dialogues import Dialogue, demander_joueurs
from roue_noel.jeu import Jeu
from roue_noel.lecture_sons import sons
from roue_noel.regles import JEUX_HASARD, MINI_JEUX


def lire_arguments(argv):
    analyseur = argparse.ArgumentParser(description="La roue de Noël")
    analyseur.add_argument("--manche", type=int, choices=(1, 2, 3),
                           help="test : démarre directement à cette manche (sans sauvegarde)")
    analyseur.add_argument("--jeu", choices=JEUX_HASARD + MINI_JEUX, metavar="JEU",
                           help="test : lance directement ce jeu (" + ", ".join(JEUX_HASARD + MINI_JEUX)
                           + ")")
    analyseur.add_argument("--joueurs", default="Alice,Bob,Chloé",
                           help="test : prénoms séparés par des virgules (avec --manche)")
    analyseur.add_argument("--score", type=int, default=500,
                           help="test : score de départ de chacun (avec --manche)")
    return analyseur.parse_args(argv)


def main():
    arguments = lire_arguments(sys.argv[1:])
    app = QApplication(sys.argv[:1])
    sons.demarrer_musique()

    if arguments.jeu and not arguments.manche:
        arguments.manche = 2 if arguments.jeu in JEUX_HASARD else 3
    if arguments.manche:                # mode test : pas d'accueil, pas de sauvegarde
        noms = [n.strip() for n in arguments.joueurs.split(",") if n.strip()]
        jeu = Jeu(noms, fichier_sauvegarde=None, manche=arguments.manche, score_depart=arguments.score)
        jeu.interface.showMaximized()
        if arguments.jeu:               # après l'ouverture de la fenêtre principale
            QTimer.singleShot(500, lambda: jeu.lancer_case(arguments.jeu))
        sys.exit(app.exec())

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
