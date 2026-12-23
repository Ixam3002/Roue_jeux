"""Point d'entrée du jeu : python main.py."""

import tkinter as tk
from tkinter import simpledialog, messagebox

from actions import GestionActions
from interface import Interface
from joueur import GestionJoueurs


# Cases disponibles pendant chaque manche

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
    "flechette", "100", "calcul mental", "150", "quizz musique", "100",
    "memory", "200", "calcul mental", "voyelle ou consonne", "calcul mental",
]

CASES_Manche3_test = [
    "calcul mental", "calcul mental", "calcul mental", "calcul mental",
    "calcul mental", "calcul mental", "calcul mental", "calcul mental", "quizz musique", "100",
    "calcul mental", "calcul mental", "calcul mental", "quizz musique", "calcul mental",
]

# Association entre le numéro de manche et ses cases
CASES_PAR_MANCHE = {
    1: CASES_Manche3_test,
    2: CASES_Manche2,
    3: CASES_Manche3,
}

VOYELLES = "aeiouy"


class Jeu:

    def __init__(self, root, noms_joueurs):

        self.root = root
        self.gestion_joueurs = GestionJoueurs(noms_joueurs)

        # Gestion de la progression
        self.numero_manche = 1
        self.numero_tour = 1
        self.partie_terminee = False

        # Cases de la manche actuelle
        self.CASES_jeux = CASES_PAR_MANCHE[self.numero_manche]

        # Création de l'interface
        self.interface = Interface(
            root=self.root,
            cases_texte=self.CASES_jeux,
            gestion_joueurs=self.gestion_joueurs,
            callback_manche=self.apres_rotation,
        )

        # Gestion des actions
        self.actions = GestionActions(
            parent=root,
            gestion_joueurs=self.gestion_joueurs,
            actualiser_scores=self.interface.actualiser_scores
        )

        self.interface.lier_gestion_actions(self.actions)

        self.interface.afficher_statut(
            f"Manche {self.numero_manche} - "
            f"Tour {self.numero_tour}. "
            f"Au tour de {self.gestion_joueurs.actuel.nom}."
        )

    # --------------------------------------------------
    # 1. FIN DE ROTATION : traitement de la case obtenue
    # --------------------------------------------------

    def apres_rotation(self, index_case=None):

        if self.partie_terminee:
            return

        # Appel sans index : cela peut venir de la validation
        # directe de la devinette dans l'interface.
        if index_case is None:
            self.verifier_fin_manche()
            return

        if not 0 <= index_case < len(self.CASES_jeux):
            return

        case = self.CASES_jeux[index_case]
        joueur = self.gestion_joueurs.actuel

        messagebox.showinfo(
            "Case obtenue",
            f"{joueur.nom} est tombé sur : {case}",
            parent=self.root,
        )

        # Exécution de l'action associée à la case
        choix_conso, choix_voyelle, question, echange = (
            self.actions.executer(case)
        )

        # Si le joueur doit proposer une lettre
        if (choix_conso or choix_voyelle) and question:

            lettre = self.actions.choisir_lettre(choix_voyelle)

            lettre_trouve = 0

            if lettre not in VOYELLES or choix_voyelle:
                lettre_trouve = self.interface.reveler_lettre(lettre)

            # Gestion de l'échange
            if echange and lettre_trouve > 0:
                self.actions._echanger(joueur)

            else:
                self.actions.calcul_point(
                    case,
                    question,
                    lettre_trouve,
                )

        # Le tour du joueur est terminé
        self.tour_suivant()

        # On vérifie immédiatement si la manche est terminée
        self.verifier_fin_manche()

    # --------------------------------------------------
    # 2. TOUR SUIVANT : passage au joueur suivant
    # --------------------------------------------------

    def tour_suivant(self):

        if self.partie_terminee:
            return

        self.gestion_joueurs.joueur_suivant()
        self.numero_tour += 1

        self.interface.actualiser_scores()

        self.interface.afficher_statut(
            f"Manche {self.numero_manche} - "
            f"Tour {self.numero_tour}. "
            f"Au tour de {self.gestion_joueurs.actuel.nom}."
        )

    # --------------------------------------------------
    # 3. VÉRIFICATION : la devinette est-elle terminée ?
    # --------------------------------------------------

    def verifier_fin_manche(self):

        if self.partie_terminee:
            return

        if self.interface.FIN_MANCHE:
            self.passer_manche()

    # --------------------------------------------------
    # 4. PASSAGE À LA MANCHE SUIVANTE
    # --------------------------------------------------

    def passer_manche(self):

        if self.partie_terminee:
            return

        # S'il n'existe plus de manche suivante
        if self.numero_manche >= len(CASES_PAR_MANCHE):

            self.partie_terminee = True

            messagebox.showinfo(
                "Fin de la partie",
                "Félicitations ! Toutes les manches sont terminées.",
                parent=self.root,
            )

            self.interface.afficher_statut("Partie terminée !")
            return

        # Passage à la manche suivante
        self.numero_manche += 1

        self.CASES_jeux = CASES_PAR_MANCHE[self.numero_manche]

        # Le compteur de tours repart à 1
        self.numero_tour = 1

        # Réinitialisation de l'interface existante
        self.interface.reinitialiser_pour_manche(self.CASES_jeux)

        self.interface.FIN_MANCHE = False

        self.interface.afficher_statut(
            f"Début de la manche {self.numero_manche} ! "
            f"Au tour de {self.gestion_joueurs.actuel.nom}."
        )


# --------------------------------------------------
# DEMANDE DES JOUEURS
# --------------------------------------------------

def demander_joueurs(root):

    noms = []

    while True:

        nom = simpledialog.askstring(
            "Nouvelle partie",
            "Nom du joueur (laisser vide pour terminer) :",
            parent=root,
        )

        if nom is None or not nom.strip():
            break

        noms.append(nom.strip())

    if not noms:
        noms = ["Joueur 1", "Joueur 2"]

    return noms


# --------------------------------------------------
# LANCEMENT DU JEU
# --------------------------------------------------

def main():

    root = tk.Tk()
    root.withdraw()

    noms = demander_joueurs(root)

    root.deiconify()

    Jeu(root, noms)

    root.mainloop()


if __name__ == "__main__":
    main()