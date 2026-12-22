"""Point d'entrée du jeu : python main.py."""

import tkinter as tk
from tkinter import simpledialog, messagebox

from actions import GestionActions
from interface import Interface
from joueur import GestionJoueurs


# Modifiez cette liste pour personnaliser les cases de la roue.
CASES_Manche1 = [
    "question", "echange", "100", "question", "200",
    "question", "50", "passe", "question", "100",
    "question", "50", "voyelle ou consonne", "question", "150",
]


CASES_Manche2 = [
    "question", "echange", "100", "question", "200",
    "question", "50", "passe", "question", "100",
    "question", "50", "voyelle ou consonne", "question", "150",
]

CASES_Manche3 = [
    "question", "echange", "100", "question", "200",
    "question", "50", "passe", "question", "100",
    "question", "50", "voyelle ou consonne", "question", "150",
]


class Jeu:
    def __init__(self, root, noms_joueurs):
        self.root = root
        self.gestion_joueurs = GestionJoueurs(noms_joueurs)
        self.numero_manche = 1

        self.interface = Interface(
            root=self.root,
            cases_texte=CASES_Manche1,
            gestion_joueurs=self.gestion_joueurs,
            callback_manche=self.manche_suivante,
        )
        self.actions = GestionActions(
            parent=self.root,
            gestion_joueurs=self.gestion_joueurs,
            actualiser_scores=self.interface.actualiser_scores,
        )

        self.interface.afficher_statut("La partie commence ! Faites tourner la roue.")

    def manche_suivante(self, index_case=None):
        # Un appel avec un index correspond à la fin d'une rotation.
        if index_case is not None:
            case = CASES_Manche1[index_case]
            joueur = self.gestion_joueurs.actuel
            messagebox.showinfo(
                "Case obtenue",
                f"{joueur.nom} est tombé sur : {case}",
                parent=self.root,
            )
            self.actions.executer(case)
            self.gestion_joueurs.joueur_suivant()
            self.numero_manche += 1
            self.interface.actualiser_scores()
            self.interface.afficher_statut(
                f"Manche {self.numero_manche} — au tour de "
                f"{self.gestion_joueurs.actuel.nom}."
            )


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


def main():
    root = tk.Tk()
    root.withdraw()
    noms = demander_joueurs(root)
    root.deiconify()
    Jeu(root, noms)
    root.mainloop()


if __name__ == "__main__":
    main()
