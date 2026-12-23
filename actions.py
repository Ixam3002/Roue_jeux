"""Actions déclenchées selon la case obtenue."""

import random
import tkinter as tk
from tkinter import messagebox, simpledialog
import Tirage_questions

from interface_mini_jeux import InterfaceMiniJeux
from quizz_musique import QuizzMusique


class GestionActions:
    def __init__(self, parent, gestion_joueurs, actualiser_scores, valeur_question=100):
        self.parent = parent
        self.gestion_joueurs = gestion_joueurs
        self.actualiser_scores = actualiser_scores
        self.valeur_question = valeur_question
        self.mises = {joueur: 0 for joueur in gestion_joueurs.joueurs}

        self.question_gen = Tirage_questions.Question_G()
        self.question_gen.lecture_excel("Questions.xlsx")

        # Le quiz conserve la liste des morceaux déjà joués dans un fichier JSON.
        self.quizz_musique = QuizzMusique()

    def executer(self, case):
        joueur = self.gestion_joueurs.actuel
        texte = str(case).strip().lower()

        conso = True
        voyelle = False
        question = True
        echange = False

        if texte == "passe":
            messagebox.showinfo("Passe", f"{joueur.nom} passe son tour.", parent=self.parent)
            conso = False
        elif texte == "echange":
            echange = True
        elif texte == "question":
            question = self._poser_question(joueur)
        elif texte == "voyelle ou consonne":
            voyelle = True
        elif texte in ["blackjack", "5 dés", "bataille", "roue loto"]:
            self.jeux_hasard()
        elif texte in ["quizz musique", "memory", "flechette", "calcul mental"]:
            self.mini_jeux(texte)
        else:
            messagebox.showinfo(
                "Case obtenue", f"{joueur.nom} est tombé sur : {case}", parent=self.parent
            )

        self.actualiser_scores()
        return conso, voyelle, question, echange

    def calcul_point(self, case, question, lettre_trouve):
        if case == "question":
            points = 300 if question else 0
        elif case in ["blackjack", "5 dés", "bataille", "roue loto",
                      "quizz musique", "memory", "flechette", "calcul mental"]:
            points = 0
        elif str(case).strip() in ["200", "150", "100", "50"]:
            points = int(str(case).strip())
        else:
            points = 0

        joueur = self.gestion_joueurs.actuel
        joueur.ajouter_points(lettre_trouve * points)

    def choisir_lettre(self, choix_voyelle):
        if choix_voyelle:
            choix = simpledialog.askstring(
                "Devinette", "\n\nSaisissez une voyelle ou une consonne:", parent=self.parent
            )
        else:
            choix = simpledialog.askstring(
                "Devinette", "\n\nSaisissez une consonne:", parent=self.parent
            )
        return choix

    def _echanger(self, joueur):
        if len(self.gestion_joueurs.joueurs) < 2:
            messagebox.showinfo(
                "Échange impossible", "Il faut au moins deux joueurs pour échanger les scores.",
                parent=self.parent,
            )
            return

        autres = [(i, j.nom) for i, j in enumerate(self.gestion_joueurs.joueurs) if j is not joueur]
        while True:
            choix = simpledialog.askstring(
                "Échange des scores",
                f"Avec quel joueur échanger ?\n" +
                "\n".join(f"- {nom}" for _, nom in autres) + "\n\nSaisissez son nom :",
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
                    "Joueur introuvable", "Le nom saisi ne correspond à aucun autre joueur.",
                    parent=self.parent,
                )
                continue
            index_autre, nom_autre = correspondance
            self.gestion_joueurs.echanger_scores(self.gestion_joueurs.index_actuel, index_autre)
            messagebox.showinfo(
                "Échange effectué", f"{joueur.nom} et {nom_autre} ont échangé les scores.",
                parent=self.parent,
            )
            return

    def _poser_question(self, joueur):
        theme, question, reponse = self.question_gen.tirage_question()
        saisie = simpledialog.askstring(
            "Question", f"{joueur.nom}, voici votre question :\n\n{question}",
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

        self.mises = {joueur: 0 for joueur in joueurs}
        mises_saisies = {}
        for joueur in joueurs:
            while True:
                saisie = simpledialog.askstring(
                    "Jeu de hasard",
                    f"{joueur.nom}, combien voulez-vous miser ?\nVotre score actuel : {joueur.score} points",
                    parent=self.parent,
                )
                if saisie is None:
                    messagebox.showinfo(
                        "Jeu annulé", "Le jeu de hasard a été annulé. Aucune mise n'a été retirée.",
                        parent=self.parent,
                    )
                    return
                try:
                    mise = int(saisie.strip())
                except ValueError:
                    messagebox.showwarning("Mise invalide", "Veuillez saisir un nombre entier.",
                                           parent=self.parent)
                    continue
                if mise < 0 or mise > joueur.score:
                    messagebox.showwarning(
                        "Mise invalide", f"La mise doit être comprise entre 0 et {joueur.score}.",
                        parent=self.parent,
                    )
                    continue
                mises_saisies[joueur] = mise
                self.mises[joueur] = mise
                self.actualiser_scores()
                break

        for joueur, mise in mises_saisies.items():
            joueur.retirer_points(mise)

        multiplicateurs = (2, 1.5, 1.25)
        places = ("premier", "deuxième", "troisième")
        joueurs_restants = joueurs.copy()
        resultats = []

        for place, multiplicateur in zip(places, multiplicateurs):
            if not joueurs_restants:
                break
            noms = "\n".join(f"- {j.nom}" for j in joueurs_restants)
            while True:
                choix = simpledialog.askstring(
                    "Résultat du jeu", f"Qui a fini {place} ?\n\n{noms}", parent=self.parent
                )
                if choix is None:
                    messagebox.showwarning(
                        "Classement incomplet",
                        "Le classement a été interrompu. Les mises ont été retirées, "
                        "mais aucun gain n'a été distribué.",
                        parent=self.parent,
                    )
                    self.actualiser_scores()
                    return
                joueur_classe = next(
                    (j for j in joueurs_restants if j.nom.casefold() == choix.strip().casefold()),
                    None,
                )
                if joueur_classe is None:
                    messagebox.showwarning(
                        "Joueur invalide", "Saisissez le nom exact d'un joueur encore disponible.",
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
        messagebox.showinfo("Résultats du jeu de hasard", "\n".join(resultats), parent=self.parent)

    def mini_jeux(self, type_jeu):
        """Fait participer les volontaires, collecte 50 points chacun, puis attribue le pot."""
        joueurs = list(self.gestion_joueurs.joueurs)
        if not joueurs:
            return

        participants = []
        for joueur in joueurs:
            if joueur.score < 50:
                messagebox.showinfo(
                    "Participation impossible",
                    f"{joueur.nom} n'a pas les 50 points nécessaires pour miser.",
                    parent=self.parent,
                )
                continue

            accepte = messagebox.askyesno(
                "Mini-jeu",
                f"{joueur.nom}, souhaitez-vous participer à {type_jeu} ?\n"
                "La participation coûte 50 points.",
                parent=self.parent,
            )
            if accepte:
                participants.append(joueur)

        if not participants:
            messagebox.showinfo(
                "Mini-jeu", "Aucun joueur ne souhaite participer. Le mini-jeu est annulé.",
                parent=self.parent,
            )
            return

        # On prélève les mises après avoir recueilli toutes les réponses.
        for joueur in participants:
            joueur.retirer_points(50)
        self.mises = {joueur: (50 if joueur in participants else 0) for joueur in joueurs}
        self.actualiser_scores()

        pot = len(participants) * 50 + 200

        def terminer_mini_jeu(nom_gagnant):
            if nom_gagnant is None:
                for joueur in participants:
                    joueur.ajouter_points(50)
                self.mises = {joueur: 0 for joueur in joueurs}
                self.actualiser_scores()
                return True

            noms_gagnants = nom_gagnant if isinstance(nom_gagnant, list) else [nom_gagnant]
            gagnants = []
            for nom in noms_gagnants:
                gagnant = next(
                    (j for j in participants if j.nom.casefold() == str(nom).strip().casefold()),
                    None,
                )
                if gagnant is None:
                    messagebox.showwarning(
                        "Gagnant invalide",
                        "Tous les gagnants doivent être des joueurs ayant participé au mini-jeu.",
                        parent=self.parent,
                    )
                    return False
                if gagnant not in gagnants:
                    gagnants.append(gagnant)

            if not gagnants:
                return False

            part = pot / len(gagnants)
            for gagnant in gagnants:
                gagnant.ajouter_points(part)

            self.mises = {joueur: 0 for joueur in joueurs}
            self.actualiser_scores()
            if len(gagnants) == 1:
                message = (
                    f"{gagnants[0].nom} remporte le mini-jeu !\n"
                    f"Pot : {len(participants) * 50} points de mises + 200 points\n"
                    f"Gain total : {pot} points."
                )
            else:
                message = (
                    f"Égalité : {', '.join(j.nom for j in gagnants)}\n"
                    f"Le pot de {pot} points est partagé.\n"
                    f"Chaque gagnant reçoit {part:g} points."
                )
            messagebox.showinfo("Mini-jeu terminé", message, parent=self.parent)
            return True

        # La fenêtre est modale et appelle terminer_mini_jeu une fois le gagnant validé.
        InterfaceMiniJeux(
            parent=self.parent,
            type_jeu=type_jeu,
            participants=participants,
            pot=pot,
            quizz_musique=self.quizz_musique,
            callback_gagnant=terminer_mini_jeu,
        )
        self.actualiser_scores()

    def _voyelle_ou_consonne(self, joueur):
        lettre = simpledialog.askstring(
            "Voyelle ou consonne", f"{joueur.nom}, saisissez une lettre :", parent=self.parent
        )
        if not lettre:
            return
        lettre = lettre.strip().lower()
        if len(lettre) != 1 or not lettre.isalpha():
            messagebox.showwarning("Saisie invalide", "Veuillez saisir une seule lettre.",
                                   parent=self.parent)
            return
        categorie = "une voyelle" if lettre in "aeiouyàâäéèêëîïôöùûü" else "une consonne"
        messagebox.showinfo("Résultat", f"La lettre {lettre.upper()} est {categorie}.",
                            parent=self.parent)
