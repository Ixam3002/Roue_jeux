"""Point d'entrée du jeu : python main.py."""

import argparse
import sys

import shiboken6
from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication

from roue_noel import sauvegarde
from roue_noel.application import FenetrePrincipale, preparer_3d
from roue_noel.dialogues import Dialogue, demander_joueurs
from roue_noel.jeu import Jeu
from roue_noel.lecture_sons import sons
from roue_noel.pont import FenetreFermee, pont
from roue_noel.regles import JEUX_HASARD, MINI_JEUX

# animations que l'on peut voir directement avec --animation
ANIMATIONS = ("traineau", "ski", "luge", "ours", "rennes", "lapins", "train", "livreurs", "famille",
              "boule", "bataille", "sapin",
              "cheminee", "livraison", "fenetre", "cadeau", "etoiles",
              "farce-score", "farce-lettre", "farce-titre", "farce-ampoules", "farce-neige", "toutes")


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
    analyseur.add_argument("--fenetre", action="store_true", help="ouvre dans une fenêtre")
    analyseur.add_argument("--animation", choices=ANIMATIONS, metavar="NOM",
                           help="test : joue cette animation en boucle (" + ", ".join(ANIMATIONS)
                           + ") ; « toutes » : partie normale avec beaucoup d'animations")
    return analyseur.parse_args(argv)


def demarrer(arguments):
    """Du lancement au premier tour. Renvoie la partie, ou None si l'accueil est fermé."""
    if arguments.animation not in (None, "toutes") and not arguments.manche:
        arguments.manche = 1
    if arguments.jeu and not arguments.manche:
        arguments.manche = 2 if arguments.jeu in JEUX_HASARD else 3
    if arguments.manche:                # mode test : pas d'accueil, pas de sauvegarde
        noms = [n.strip() for n in arguments.joueurs.split(",") if n.strip()]
        jeu = Jeu(noms, fichier_sauvegarde=None, manche=arguments.manche, score_depart=arguments.score,
                  tirage=arguments.animation is None)
        if arguments.animation == "farce-lettre":
            jeu.interface.reveler_phrase()          # il faut des lettres à cacher
        if arguments.jeu:
            jeu.lancer_case(arguments.jeu)
        return jeu

    etat = sauvegarde.lire()
    if etat and not Dialogue.choix(
            "Partie en cours", f"Une partie sauvegardée existe :\n{sauvegarde.resume(etat)}",
            [("Reprendre", True), ("Nouvelle partie", False)], "traineau"):
        etat = None
    if etat:
        return Jeu(etat=etat)
    noms = demander_joueurs()
    if noms is None:
        return None
    sauvegarde.supprimer()
    return Jeu(noms)


def main():
    arguments = lire_arguments(sys.argv[1:])
    app = QGuiApplication(sys.argv[:1])
    preparer_3d()
    if arguments.animation != "toutes":
        pont().demonstration = arguments.animation or ""
    fenetre = FenetrePrincipale(pont())
    if arguments.animation == "toutes":
        pont().definir_animations(4)
    fenetre.afficher(False if arguments.fenetre else None)
    sons.demarrer_musique()
    parties = []                        # garde la partie en vie

    def lancer():
        try:
            jeu = demarrer(arguments)
        except FenetreFermee:
            return
        if jeu is None:
            fenetre.close()
        parties.append(jeu)

    QTimer.singleShot(0, lancer)
    code = app.exec()
    pont().fermer()
    shiboken6.delete(fenetre)           # le QML disparaît avant le pont qu'il utilise
    sys.exit(code)


if __name__ == "__main__":
    main()
