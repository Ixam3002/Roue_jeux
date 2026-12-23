"""Point d'entrée du jeu : python main.py."""

import sys

from PySide6.QtWidgets import QApplication

from actions import GestionActions
from dialogues import SAPIN, Dialogue, Message, demander_joueurs
from interface import Interface
from joueur import GestionJoueurs
from regles import meme_phrase

# Mettre True pour que la manche 1 utilise les cases de test (calcul mental).
MODE_TEST = False

CASES_Manche1 = [
    "question", "echange", "100", "question", "200", "question",
    "50", "question", "passe", "150", "question",
    "50", "question", "100", "voyelle ou consonne",
]
CASES_Manche2 = [
    "blackjack", "echange", "5 dés", "200",
    "roue loto", "100", "bataille", "150", "blackjack", "100",
    "5 dés", "200", "roue loto", "voyelle ou consonne", "bataille",
]
CASES_Manche3 = [
    "quizz musique", "echange", "memory", "200",
    "image floue", "100", "calcul mental", "150", "quizz musique", "100",
    "memory", "200", "calcul mental", "voyelle ou consonne", "calcul mental",
]
CASES_Manche3_test = ["blackjack"] * 0 + ["5 dés"] * 0 + \
    ["bataille"] * 0 + ["roue loto"] *0 + \
    ["calcul mental"] * 0 + ["quizz musique"] * 0 + ["memory"]*0 + ["image floue"] * 0 + \
    ["question"] * 0 + ['50'] * 15
    

CASES_PAR_MANCHE = {
    1: CASES_Manche3_test if MODE_TEST else CASES_Manche1,
    2: CASES_Manche2,
    3: CASES_Manche3,
}

BONUS_REPONSE = 500


class Jeu:

    def __init__(self, noms_joueurs):
        self.gestion_joueurs = GestionJoueurs(noms_joueurs)
        self.numero_manche = 1
        self.numero_tour = 1
        self.partie_terminee = False
        self.interface = Interface(CASES_PAR_MANCHE[1], self.gestion_joueurs,
                                   self.apres_rotation, self.proposer_reponse)
        self.actions = GestionActions(self.interface, self.gestion_joueurs,
                                      self.interface.actualiser_scores)
        self.interface.lier_gestion_actions(self.actions)
        self._annoncer_tour()

    def _annoncer_tour(self):
        self.interface.afficher_statut(
            f"Manche {self.numero_manche}, tour {self.numero_tour}. "
            f"Au tour de {self.gestion_joueurs.actuel.nom}.")

    def apres_rotation(self, index_case):
        """Fin de rotation : on traite la case obtenue puis on passe au suivant."""
        cases = CASES_PAR_MANCHE[self.numero_manche]
        if self.partie_terminee or not 0 <= index_case < len(cases):
            return
        self.interface.occupe = True
        try:
            case = cases[index_case]
            joueur = self.gestion_joueurs.actuel
            Message.afficher(self.interface, "Case obtenue",
                             f"{joueur.nom} est tombé sur : {case}", "renne")
            conso, voyelle, question, echange = self.actions.executer(case)

            if (conso or voyelle) and question:
                lettre = self.actions.choisir_lettre(voyelle)
                trouvees = self.interface.reveler_lettre(lettre) if lettre else 0
                if lettre and not trouvees:
                    Message.afficher(self.interface, "Raté !",
                                     f"Pas de nouvelle lettre « {lettre.upper()} ».", "pingouin")
                if echange:
                    if trouvees:
                        self.actions.echanger(joueur)
                else:
                    self.actions.calcul_point(case, question, trouvees)

                if lettre:
                    veut_proposer = Dialogue.oui_non(
                        self.interface,
                        "Proposition",
                        f"{joueur.nom}, veux-tu faire une proposition pour la phrase ?",
                        "lutin",
                    )
                    if veut_proposer:
                        self.proposer_reponse()
                        if self.partie_terminee:
                            return

            self.tour_suivant()
        finally:
            self.interface.occupe = False

    def tour_suivant(self):
        self.gestion_joueurs.joueur_suivant()
        self.numero_tour += 1
        self._annoncer_tour()

    def proposer_reponse(self):
        if self.partie_terminee:
            return
        joueur = self.gestion_joueurs.actuel
        reponse = Dialogue.saisie(self.interface, "La devinette",
                                  f"{joueur.nom}, quelle est la phrase ?", "lutin")
        if reponse is None:
            return
        enigme = self.interface.enigme
        if not meme_phrase(reponse, enigme.phrase):
            Message.afficher(self.interface, "Perdu",
                             "La réponse n'est pas correcte.", "pingouin")
            return
        joueur.ajouter_points(BONUS_REPONSE)
        Message.afficher(self.interface, "Bravo !",
                         f"{joueur.nom} a trouvé : {enigme.phrase}\n+ {BONUS_REPONSE} points",
                         "traineau", SAPIN, 2)
        self.passer_manche()

    def passer_manche(self):
        if self.numero_manche >= len(CASES_PAR_MANCHE):
            self.partie_terminee = True
            self.interface.occupe = True
            classement = "\n".join(f"{i}. {j.nom} : {j.score:g} points" for i, j in
                                   enumerate(self.gestion_joueurs.classement(), 1))
            self.interface.afficher_statut("Partie terminée ! Joyeux Noël !")
            Message.afficher(self.interface, "Fin de la partie", classement,
                             "troupeau", SAPIN, 2)
            return
        self.numero_manche += 1
        self.numero_tour = 1
        self.interface.reinitialiser_pour_manche(CASES_PAR_MANCHE[self.numero_manche])
        self._annoncer_tour()


def main():
    app = QApplication(sys.argv)
    noms = demander_joueurs()
    if noms is None:
        return
    jeu = Jeu(noms)
    jeu.interface.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
