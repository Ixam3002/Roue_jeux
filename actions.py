"""Actions déclenchées selon la case obtenue."""

import random
import tkinter as tk
from tkinter import messagebox, simpledialog
import Tirage_questions


class GestionActions:
    # Exemples de questions : à remplacer par les questions de votre jeu.

    def __init__(self, parent, gestion_joueurs, actualiser_scores, valeur_question=100):
        self.parent = parent
        self.gestion_joueurs = gestion_joueurs
        self.actualiser_scores = actualiser_scores
        self.valeur_question = valeur_question
        self.mises = {joueur: 0 for joueur in gestion_joueurs.joueurs}

        self.question_gen = Tirage_questions.Question_G()
        self.question_gen.lecture_excel("Questions.xlsx")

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

        elif texte in ["blackjack", "5 dés", "bataille", "roue loto"]:
            self.jeux_hasard()

        else:
            messagebox.showinfo(
                "Case obtenue",
                f"{joueur.nom} est tombé sur : {case}",
                parent=self.parent,
            )

        self.actualiser_scores()

        return conso, voyelle, question, echange

    def calcul_point(self, case, question, lettre_trouve):

        if case == "question":
            if question:
                points = 300
            else:
                points = 0
        elif case in ["blackjack", "5 dés", "bataille", "roue loto"]:
            points = 0
        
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
        theme, question, reponse = self.question_gen.tirage_question()

        saisie = simpledialog.askstring(
            "Question",
            f"{joueur.nom}, voici votre question :\n\n{question}",
            parent=self.parent,
        )
        if saisie is None:
            return False
        
        return saisie.strip().casefold() == reponse.casefold()
        


    def jeux_hasard(self):
        """Organise les mises, puis distribue les gains selon le classement."""

        joueurs = self.gestion_joueurs.joueurs
        if not joueurs:
            return

        # Les mises sont conservées sur l'objet GestionActions pour que
        # l'interface puisse les lire et les afficher.
        self.mises = {joueur: 0 for joueur in joueurs}

        # On demande d'abord toutes les mises. Aucun score n'est modifié
        # tant que toutes les saisies ne sont pas valides.
        mises_saisies = {}
        for joueur in joueurs:
            while True:
                saisie = simpledialog.askstring(
                    "Jeu de hasard",
                    f"{joueur.nom}, combien voulez-vous miser ?\n"
                    f"Votre score actuel : {joueur.score} points",
                    parent=self.parent,
                )

                if saisie is None:
                    messagebox.showinfo(
                        "Jeu annulé",
                        "Le jeu de hasard a été annulé. Aucune mise n'a été retirée.",
                        parent=self.parent,
                    )
                    return

                try:
                    mise = int(saisie.strip())
                except ValueError:
                    messagebox.showwarning(
                        "Mise invalide",
                        "Veuillez saisir un nombre entier.",
                        parent=self.parent,
                    )
                    continue

                if mise < 0 or mise > joueur.score:
                    messagebox.showwarning(
                        "Mise invalide",
                        f"La mise doit être comprise entre 0 et {joueur.score}.",
                        parent=self.parent,
                    )
                    continue

                mises_saisies[joueur] = mise
                self.mises[joueur] = mise

                # Actualise l'affichage immédiatement
                self.actualiser_scores()
                break

        # Retrait des mises après validation de toutes les saisies.
        for joueur, mise in mises_saisies.items():
            joueur.retirer_points(mise)

        # Le classement est saisi par nom, sans pouvoir choisir deux fois
        # le même joueur.
        multiplicateurs = (2, 1.5, 1.25)
        places = ("premier", "deuxième", "troisième")
        joueurs_restants = joueurs.copy()
        resultats = []

        for place, multiplicateur in zip(places, multiplicateurs):
            if not joueurs_restants:
                break

            noms = "\n".join(f"- {joueur.nom}" for joueur in joueurs_restants)
            while True:
                choix = simpledialog.askstring(
                    "Résultat du jeu",
                    f"Qui a fini {place} ?\n\n{noms}",
                    parent=self.parent,
                )

                if choix is None:
                    # Les mises restent retirées : le classement doit être
                    # complété pour distribuer les gains.
                    messagebox.showwarning(
                        "Classement incomplet",
                        "Le classement a été interrompu. Les mises ont été "
                        "retirées, mais aucun gain n'a été distribué.",
                        parent=self.parent,
                    )
                    self.actualiser_scores()
                    return

                joueur_classe = next(
                    (
                        j for j in joueurs_restants
                        if j.nom.casefold() == choix.strip().casefold()
                    ),
                    None,
                )

                if joueur_classe is None:
                    messagebox.showwarning(
                        "Joueur invalide",
                        "Saisissez le nom exact d'un joueur encore disponible.",
                        parent=self.parent,
                    )
                    continue

                joueurs_restants.remove(joueur_classe)
                gain = self.mises[joueur_classe] * multiplicateur
                joueur_classe.ajouter_points(gain)
                resultats.append(
                    f"{place.capitalize()} : {joueur_classe.nom} "
                    f"(mise : {self.mises[joueur_classe]} ; gain : {gain:g})"
                )
                break

        self.actualiser_scores()
        messagebox.showinfo(
            "Résultats du jeu de hasard",
            "\n".join(resultats),
            parent=self.parent,
        )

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
