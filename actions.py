"""Actions déclenchées selon la case obtenue."""

import random

from dialogues import SAPIN, Dialogue, Message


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
        self.manche = 1
        self.cases = []

    def nouvelle_manche(self, numero, cases):
        """À appeler au début de chaque manche."""
        self.manche = numero
        self.cases = cases

    def executer(self, case):
        joueur = self.gestion_joueurs.actuel
        texte = str(case).strip().lower()

        # Les cases numériques ajoutent directement leur valeur au score.
        try:
            points = int(texte)
        except ValueError:
            points = None

        if points is not None:
            joueur.ajouter_points(points)
            self._annoncer_gain(joueur, points)

        elif texte == "passe":
            Message.afficher(
                self.parent, "Tour passé",
                f"Pas de chance, {joueur.nom} passe son tour.",
                image="pingouin")

        elif texte == "echange":
            self._echanger(joueur)

        elif texte == "question":
            self._poser_question(joueur)

        elif texte == "voyelle ou consonne":
            self._voyelle_ou_consonne(joueur)

        else:
            Message.afficher(
                self.parent, "Case obtenue",
                f"{joueur.nom} est tombé sur : {case}")

        self.actualiser_scores()

    def _niveau(self, points):
        """De 0 (petit gain) à 3 (le plus gros gain de la manche en cours)."""
        valeurs = {int(c) for c in self.cases if str(c).strip().isdigit()}
        valeurs = sorted(valeurs | {points})
        if len(valeurs) == 1:
            return 2
        return round(3 * valeurs.index(points) / (len(valeurs) - 1))

    def _annoncer_gain(self, joueur, points):
        # plus on gagne par rapport à la manche, plus la fête est grande
        titre, texte, image, fete = [
            ("+ {p} points", "{n}, c'est toujours ça de pris !", "lapin", 0),
            ("+ {p} points !", "Bravo {n}, joli lancer !", "renne", 0),
            ("Super ! + {p} points",
             "{n}, tout le troupeau t'applaudit !", "troupeau", 1),
            ("JACKPOT ! + {p} points",
             "Incroyable {n} ! Le Père Noël t'a gâté !", "traineau", 2),
        ][self._niveau(points)]
        Message.afficher(
            self.parent, titre.format(p=points),
            texte.format(n=joueur.nom),
            image=image, couleur=SAPIN, fete=fete)

    def _echanger(self, joueur):
        if len(self.gestion_joueurs.joueurs) < 2:
            Message.afficher(
                self.parent, "Échange impossible",
                "Il faut au moins deux joueurs pour échanger les scores.",
                image="lapin")
            return

        # un bouton par joueur : plus besoin de taper son nom
        options = [
            (f"{j.nom} ({j.score})", i)
            for i, j in enumerate(self.gestion_joueurs.joueurs)
            if j is not joueur
        ]
        index_autre = Dialogue.choix(
            self.parent, "Échange des scores",
            f"{joueur.nom}, avec qui veux-tu échanger ton score ?",
            options + [("Personne", None)])
        if index_autre is None:
            return

        nom_autre = self.gestion_joueurs.joueurs[index_autre].nom
        self.gestion_joueurs.echanger_scores(
            self.gestion_joueurs.index_actuel, index_autre)
        Message.afficher(
            self.parent, "Échange effectué !",
            f"{joueur.nom} et {nom_autre} ont échangé leurs scores.",
            image="lapin", couleur=SAPIN)

    def _poser_question(self, joueur):
        question, reponse = self.QUESTIONS[
            self.index_question % len(self.QUESTIONS)
        ]
        self.index_question += 1

        saisie = Dialogue.saisie(
            self.parent, f"Question pour {joueur.nom}", question,
            image="lutin", parchemin=True)
        if saisie is None:
            return

        if saisie.strip().casefold() == reponse.casefold():
            joueur.ajouter_points(self.valeur_question)
            Message.afficher(
                self.parent, "Bonne réponse !",
                f"Bravo, tu gagnes {self.valeur_question} points.",
                image="lutin", couleur=SAPIN, fete=2)
        else:
            Message.afficher(
                self.parent, "Mauvaise réponse",
                f"La bonne réponse était : {reponse}.",
                image="pingouin")

    def _voyelle_ou_consonne(self, joueur):
        lettre = Dialogue.saisie(
            self.parent, "Voyelle ou consonne",
            f"{joueur.nom}, écris une lettre :", image="lapin")
        if not lettre:
            return

        lettre = lettre.strip().lower()
        if len(lettre) != 1 or not lettre.isalpha():
            Message.afficher(
                self.parent, "Oups !",
                "Il fallait écrire une seule lettre.", image="pingouin")
            return

        categorie = "une voyelle" if lettre in "aeiouyàâäéèêëîïôöùûü" else "une consonne"
        Message.afficher(
            self.parent, "Résultat",
            f"La lettre {lettre.upper()} est {categorie}.", image="lapin")
