"""Actions déclenchées selon la case obtenue."""

import random
import tkinter as tk
from tkinter import messagebox, simpledialog


class GestionActions:
    # Exemples de questions : à remplacer par les questions de votre jeu.
    QUESTIONS = [
        ("Quelle est la capitale de l'Italie ?", "rome"),
        ("Combien font 7 x 8 ?", "56"),
        ("Quelle planète est surnommée la planète rouge ?", "mars"),
        ("Combien de côtés possède un hexagone ?", "6"),
        ("Quel est le plus grand océan du monde ?", "pacifique"),
    ]

    def __init__(self, parent, gestion_joueurs, actualiser_scores, valeur_question=100):
        self.parent = parent
        self.gestion_joueurs = gestion_joueurs
        self.actualiser_scores = actualiser_scores
        self.valeur_question = valeur_question
        self.index_question = 0

    def executer(self, case):
        joueur = self.gestion_joueurs.actuel
        texte = str(case).strip().lower()

        conso = True
        voyelle = False
        question = True
        echange = False

        # Les cases numériques ajoutent directement leur valeur au score.
       
        if texte == "passe":
            messagebox.showinfo(
                "Passe",
                f"{joueur.nom} passe son tour.",
                parent=self.parent,
            )
            conso = False

        elif texte == "echange":
            conso = True
            echange = True            

        elif texte == "question":
            question = self._poser_question(joueur)

        elif texte == "voyelle ou consonne":
            voyelle = True

        else:
            messagebox.showinfo(
                "Case obtenue",
                f"{joueur.nom} est tombé sur : {case}",
                parent=self.parent,
            )

        self.actualiser_scores()

        return conso, voyelle, question, echange

    def calcul_point(self, case, question, lettre_trouve):

        if case == "question" and question:
                points = 300
        
        elif case in ["200", "150", "100", "50"]:
            texte = str(case).strip().lower()
            points = int(texte)

        joueur = self.gestion_joueurs.actuel
        joueur.ajouter_points(lettre_trouve * points)

        
    def choisir_lettre(self, choix_voyelle):
        if choix_voyelle:
            choix = simpledialog.askstring(
                                    "Devinette",
                                    "\n\nSaisissez une voyelle ou une consonne:",
                                )
        else:
            choix = simpledialog.askstring(
                            "Devinette",
                            "\n\nSaisissez une consonne:",
                        )
        return choix

    def _echanger(self, joueur):
        if len(self.gestion_joueurs.joueurs) < 2:
            messagebox.showinfo(
                "Échange impossible",
                "Il faut au moins deux joueurs pour échanger les scores.",
                parent=self.parent,
            )
            return

        autres = [
            (i, j.nom)
            for i, j in enumerate(self.gestion_joueurs.joueurs)
            if j is not joueur
        ]
        correspondance = None

        while correspondance is None:
            choix = simpledialog.askstring(
                "Échange des scores",
                "Avec quel joueur échanger ?\n" +
                "\n".join(f"- {nom}" for _, nom in autres) +
                "\n\nSaisissez son nom :",
                parent=self.parent,
            )
            if not choix:
                return

            correspondance = next(
                ((i, nom) for i, nom in autres if nom.casefold() == choix.strip().casefold()),
                None,
            )
            if correspondance is None:
                messagebox.showwarning(
                    "Joueur introuvable",
                    "Le nom saisi ne correspond à aucun autre joueur.",
                    parent=self.parent,
                )

            else:
                index_autre, nom_autre = correspondance
                self.gestion_joueurs.echanger_scores(
                    self.gestion_joueurs.index_actuel, index_autre
                )
                messagebox.showinfo(
                    "Échange effectué",
                    f"{joueur.nom} et {nom_autre} ont échangé leurs scores.",
                    parent=self.parent,
                )

    def _poser_question(self, joueur):
        question, reponse = self.QUESTIONS[
            self.index_question % len(self.QUESTIONS)
        ]
        self.index_question += 1

        saisie = simpledialog.askstring(
            "Question",
            f"{joueur.nom}, voici votre question :\n\n{question}",
            parent=self.parent,
        )
        if saisie is None:
            return False
        
        return saisie.strip().casefold() == reponse.casefold()
        

    def _voyelle_ou_consonne(self, joueur):
        lettre = simpledialog.askstring(
            "Voyelle ou consonne",
            f"{joueur.nom}, saisissez une lettre :",
            parent=self.parent,
        )
        if not lettre:
            return

        lettre = lettre.strip().lower()
        if len(lettre) != 1 or not lettre.isalpha():
            messagebox.showwarning(
                "Saisie invalide",
                "Veuillez saisir une seule lettre.",
                parent=self.parent,
            )
            return

        categorie = "une voyelle" if lettre in "aeiouyàâäéèêëîïôöùûü" else "une consonne"
        messagebox.showinfo(
            "Résultat",
            f"La lettre {lettre.upper()} est {categorie}.",
            parent=self.parent,
        )
