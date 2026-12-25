"""Point d'entrée du jeu : python main.py."""

import random
import sys

from PySide6.QtWidgets import QApplication

from roue_noel.actions import GestionActions
from roue_noel.case_alea import equilibrage_case
from roue_noel.dialogues import SAPIN, Dialogue, Message, demander_joueurs
from roue_noel.interface import Interface
from roue_noel.joueur import GestionJoueurs
from roue_noel.lecture_sons import sons
from roue_noel.regles import meme_phrase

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
    "memory", "200", "image floue", "voyelle ou consonne", "calcul mental",
]
CASES_Manche3_test = ["blackjack"] * 0 + ["5 dés"] * 0 + \
    ["bataille"] * 0 + ["roue loto"] *0 + \
    ["calcul mental"] * 0 + ["quizz musique"] * 15 + ["memory"]*0 + ["image floue"] * 0 + \
    ["question"] * 0 + ['50'] * 0 + ["voyelle ou consonne"] * 0
    

CASES_PAR_MANCHE = {
    1: CASES_Manche3_test if MODE_TEST else CASES_Manche1,
    2: CASES_Manche2,
    3: CASES_Manche3,
}

ANNONCES_MANCHE = {
    2: (
        "Manche 2 — Jeux de hasard",
        "Les jeux sont : blackjack, le meilleur des 5 dés, "
        "la roue du loto, la bataille.",
    ),
    3: (
        "Manche 3 — Mini-jeux",
        "Les jeux sont : quizz musical, memory, calcul mental, image floutée.",
    ),
}

BONUS_REPONSE = 500

Compteur_cases_jeux = {2 : {"blackjack" : 0, "5 dés" : 0, "bataille" : 0, "roue loto" : 0},
                       3 : {"calcul mental" : 0, "quizz musique" : 0, "memory" : 0, "image floue" : 0}}


class Jeu:

    def __init__(self, noms_joueurs):
        self.gestion_joueurs = GestionJoueurs(noms_joueurs)
        random.shuffle(self.gestion_joueurs.joueurs)
        self.numero_manche = 1
        self.numero_tour = 1
        self.partie_terminee = False
        self.interface = Interface(CASES_PAR_MANCHE[1], self.gestion_joueurs,
                                   self.apres_rotation, self.proposer_reponse)
        self.actions = GestionActions(self.interface, self.gestion_joueurs,
                                      self.interface.actualiser_scores)
        self.interface.lier_gestion_actions(self.actions)
        self._annoncer_ordre_joueurs()
        sons.jouer_effet("debut_manche")
        self._annoncer_tour()

    def _annoncer_ordre_joueurs(self):
        ordre = "\n".join(
            f"{i}. {j.nom}"
            for i, j in enumerate(self.gestion_joueurs.joueurs, 1)
        )
        Message.afficher(
            self.interface,
            "Manche question : bonne chance à tous !",
            f"Ordre de passage tiré au sort :\n\n{ordre}",
            "troupeau",
            SAPIN,
        )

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
            # --- Incrémentation du compteur ---
            if self.numero_manche in Compteur_cases_jeux and case in Compteur_cases_jeux[self.numero_manche]:
                Compteur_cases_jeux[self.numero_manche][case] += 1
            Message.afficher(self.interface, "Case obtenue",
                             f"{joueur.nom} est tombé sur : {case}", "renne")
            conso, voyelle, question, echange = self.actions.executer(case)

            if (conso or voyelle) and question:
                lettre = self.actions.choisir_lettre(voyelle)
                trouvees, consonnes_trouvees = self.interface.reveler_lettre(lettre) if lettre else 0
                if lettre and not trouvees:
                    sons.jouer_effet("perdu")
                    Message.afficher(self.interface, "Raté !",
                                     f"Pas de nouvelle lettre « {lettre.upper()} ».", "pingouin")

                if echange:
                    if trouvees:
                        self.actions.echanger(joueur)
                else:
                    self.actions.calcul_point(case, question, trouvees)

                if consonnes_trouvees:
                    Message.afficher(self.interface, "Bravo !",
                                    "Toutes les consonnes ont été trouvées !", "lutin")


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

        # --- Rééquilibrage des cases pour les manches 2 et 3 ---
        if self.numero_manche in Compteur_cases_jeux:
            nouvelles_cases = equilibrage_case(
                CASES_PAR_MANCHE[self.numero_manche],
                Compteur_cases_jeux[self.numero_manche],
                self.numero_tour,
                seuil_ecart=1
            )
            CASES_PAR_MANCHE[self.numero_manche] = nouvelles_cases
            # Met à jour l'affichage visuel de la roue sans réinitialiser la manche
            if hasattr(self.interface, "roue"):
                self.interface.roue.cases = nouvelles_cases
                self.interface.roue.update()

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
        self.interface.reveler_phrase()
        joueur.ajouter_points(BONUS_REPONSE)
        sons.jouer_effet("enigme_trouvee")
        Message.afficher(self.interface, "Bravo !",
                         f"{joueur.nom} a trouvé : {enigme.phrase}\n+ {BONUS_REPONSE} points",
                         "traineau", SAPIN, 2)
        self.passer_manche()

    def _formater_classement(self):
        rangs = {1: "1er", 2: "2e", 3: "3e"}
        lignes = []
        for i, j in enumerate(self.gestion_joueurs.classement(), 1):
            place = rangs.get(i, f"{i}e")
            lignes.append(f"{place} : {j.nom} ({j.score:g} points)")
        return "\n".join(lignes)

    def passer_manche(self):
        classement = self._formater_classement()

        if self.numero_manche >= len(CASES_PAR_MANCHE):
            self.partie_terminee = True
            self.interface.occupe = True
            self.interface.afficher_statut("Partie terminée ! Joyeux Noël !")
            Message.afficher(
                self.interface,
                f"Fin de la manche {self.numero_manche}",
                f"Classement final :\n\n{classement}",
                "troupeau",
                SAPIN,
                2,
            )
            return

        manche_finie = self.numero_manche
        self.numero_manche += 1
        self.numero_tour = 1

        Message.afficher(
            self.interface,
            f"Fin de la manche {manche_finie}",
            f"Classement de la manche :\n\n{classement}",
            "renne",
            SAPIN,
        )

        veut_proposer = Dialogue.oui_non(
                                self.interface,
                                "Proposition",
                                "veux-tu faire refaire la même manche ?",
                                "lutin",
                            )

        if veut_proposer:
            self.numero_manche -= 1

        else:
            titre_suivante, details_suivante = ANNONCES_MANCHE.get(
                self.numero_manche,
                (f"Manche {self.numero_manche}", "Nouvelle manche !"),
            )
            Message.afficher(
                self.interface,
                titre_suivante,
                details_suivante,
                "lutin",
                SAPIN,
            )

        #ajout de 100 points après chaque manche
        for joueur in self.gestion_joueurs.joueurs:
            joueur.ajouter_points(100)

        self.interface.reinitialiser_pour_manche(CASES_PAR_MANCHE[self.numero_manche])
        sons.jouer_effet("debut_manche")
        self._annoncer_tour()

def main():
    app = QApplication(sys.argv)
    sons.demarrer_musique()
    noms = demander_joueurs()
    if noms is None:
        return
    
    jeu = Jeu(noms)
    jeu.interface.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()