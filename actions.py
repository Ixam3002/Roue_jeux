"""Actions déclenchées selon la case obtenue (règles de la branche « interface »)."""

from pathlib import Path

import images_mystere
import Tirage_questions
from dialogues import ROUGE, SAPIN, Dialogue, Message
from mini_jeux import (CalculMental, ImageFloue, Memory, MiniJeu,
                       SelectionParticipants)
from quizz_musique import QuizzMusique
from regles import (GAINS_HASARD, JEUX_HASARD, MINI_JEUX, NIVEAUX, POINTS_LETTRE_QUESTION,
                    lettre_valide, points_par_lettre)

DOSSIER = Path(__file__).resolve().parent


class GestionActions:
    def __init__(self, parent, gestion_joueurs, actualiser_scores):
        self.parent = parent
        self.gestion_joueurs = gestion_joueurs
        self.actualiser_scores = actualiser_scores
        self.mises = {joueur: 0 for joueur in gestion_joueurs.joueurs}
        self.question_gen = Tirage_questions.Question_G()
        self.question_gen.lecture_excel(DOSSIER / "Questions_niveaux.xlsx")
        self.quizz_musique = QuizzMusique()
        self.images_vues = set()

    def executer(self, case):
        """Renvoie (le joueur peut proposer une lettre, voyelle autorisée,
        question réussie, échange en attente)."""
        joueur = self.gestion_joueurs.actuel
        texte = str(case).strip().lower()
        conso, voyelle, question, echange = True, False, True, False

        if texte == "passe":
            Message.afficher(self.parent, "Tour passé",
                             f"Pas de chance, {joueur.nom} passe son tour.", "pingouin")
            conso = False
        elif texte == "echange":
            echange = True
        elif texte == "question":
            question = self._poser_question(joueur)
        elif texte == "voyelle ou consonne":
            voyelle = True
        elif texte in JEUX_HASARD:
            self.jeux_hasard(texte)
        elif texte in MINI_JEUX:
            self.mini_jeux(texte)

        self.actualiser_scores()
        return conso, voyelle, question, echange

    def choisir_lettre(self, voyelle_autorisee):
        """Redemande tant que la saisie est refusée. None = le joueur renonce."""
        joueur = self.gestion_joueurs.actuel
        quoi = "une voyelle ou une consonne" if voyelle_autorisee else "une consonne"
        consigne = f"{joueur.nom}, propose {quoi} :"
        while True:
            saisie = Dialogue.saisie(self.parent, "La devinette", consigne, "lapin")
            if saisie is None:
                return None
            lettre = lettre_valide(saisie, voyelle_autorisee)
            if lettre:
                return lettre
            consigne = f"Il faut {quoi} (une seule lettre) :"

    def calcul_point(self, case, question, lettres_trouvees):
        gain = lettres_trouvees * points_par_lettre(case, question)
        joueur = self.gestion_joueurs.actuel
        joueur.ajouter_points(gain)
        self.actualiser_scores()
        if gain:
            self._annoncer_gain(joueur, gain)

    def _annoncer_gain(self, joueur, gain):
        titre, texte, image, fete = (
            ("+ {p} points", "{n}, c'est toujours ça de pris !", "lapin", 0) if gain < 150 else
            ("+ {p} points !", "Bravo {n}, joli lancer !", "renne", 0) if gain < 300 else
            ("Super ! + {p} points", "{n}, tout le troupeau t'applaudit !", "troupeau", 1)
            if gain < 600 else
            ("JACKPOT ! + {p} points", "Incroyable {n} ! Le Père Noël t'a gâté !", "traineau", 2))
        Message.afficher(self.parent, titre.format(p=gain), texte.format(n=joueur.nom),
                         image, SAPIN, fete)

    def echanger(self, joueur):
        joueurs = self.gestion_joueurs.joueurs
        if len(joueurs) < 2:
            Message.afficher(self.parent, "Échange impossible",
                             "Il faut au moins deux joueurs.", "lapin")
            return
        autre = Dialogue.joueur(
            self.parent, "Échange des scores", f"{joueur.nom}, avec qui échanger ton score ?",
            [j for j in joueurs if j is not joueur], joueurs, annuler="Personne")
        if autre is None:
            return
        self.gestion_joueurs.echanger_scores(joueurs.index(joueur), joueurs.index(autre))
        self.actualiser_scores()
        Message.afficher(self.parent, "Échange effectué !",
                         f"{joueur.nom} et {autre.nom} ont échangé leurs scores.", "lapin", SAPIN)

    def _poser_question(self, joueur):
        """Niveau au choix, puis la réponse est validée à l'oral. True si correcte."""
        niveau = None
        while niveau is None:
            niveau = Dialogue.choix(
                self.parent, f"Question pour {joueur.nom}",
                f"{joueur.nom}, choisis la difficulté :",
                [(f"{libelle} (+{points})", cle, couleur) for (cle, (libelle, points)), couleur
                 in zip(NIVEAUX.items(), (SAPIN, "#B45309", ROUGE))], "lutin")
        libelle, points = NIVEAUX[niveau]
        theme, question, reponse = self.question_gen.tirage_question(niveau)
        titre = f"{libelle} : {points} points"
        enonce = f"{theme}\n\n{question}"

        while not Dialogue.choix(self.parent, titre, enonce,
                                 [("Voir la réponse", True)], "lutin"):
            pass
        correcte = None
        while correcte is None:
            correcte = Dialogue.choix(
                self.parent, titre, f"{enonce}\n\nRéponse : {reponse}",
                [("Réponse correcte", True, SAPIN), ("Réponse fausse", False, ROUGE)], "lutin")

        if not correcte:
            Message.afficher(self.parent, "Mauvaise réponse",
                             f"La bonne réponse était : {reponse}", "pingouin")
            return False
        joueur.ajouter_points(points)
        self.actualiser_scores()
        Message.afficher(self.parent, f"Bonne réponse ! + {points} points",
                         "Propose maintenant une lettre : "
                         f"+ {POINTS_LETTRE_QUESTION} points à chaque apparition.",
                         "lutin", SAPIN, 2)
        return True

    def jeux_hasard(self, type_jeu):
        """Organise les mises, puis distribue les gains selon le classement."""
        joueurs = self.gestion_joueurs.joueurs
        mises = {}
        for joueur in joueurs:
            consigne = f"{joueur.nom}, combien veux-tu miser ?\nTon score : {joueur.score:g} points"
            while True:
                saisie = Dialogue.saisie(self.parent, type_jeu.capitalize(), consigne, "cadeau")
                if saisie is None:
                    self.mises = {j: 0 for j in joueurs}
                    Message.afficher(self.parent, "Jeu annulé",
                                     "Aucune mise n'a été retirée.", "pingouin")
                    return
                try:
                    mise = int(saisie.strip())
                except ValueError:
                    mise = -1
                if 0 <= mise <= joueur.score:
                    break
                consigne = f"{joueur.nom}, la mise doit être un nombre entre 0 et {joueur.score:g}."
            mises[joueur] = self.mises[joueur] = mise
            self.actualiser_scores()

        for joueur, mise in mises.items():
            joueur.retirer_points(mise)
        self.actualiser_scores()

        restants, resultats = list(joueurs), []
        for place, multiplicateur in GAINS_HASARD:
            if not restants:
                break
            gagnant = Dialogue.joueur(
                self.parent, "Résultat du jeu", f"Qui a fini {place} ?", restants, joueurs,
                "troupeau", annuler="Interrompre")
            if gagnant is None:
                Message.afficher(self.parent, "Classement interrompu",
                                 "Les mises sont perdues pour les joueurs non classés.",
                                 "pingouin")
                break
            restants.remove(gagnant)
            gain = mises[gagnant] * multiplicateur
            gagnant.ajouter_points(gain)
            resultats.append(f"{place.capitalize()} : {gagnant.nom}\n"
                             f"mise {mises[gagnant]:g} × {multiplicateur:g} = {gain:g} points")

        self.mises = {j: 0 for j in joueurs}
        self.actualiser_scores()
        if resultats:
            if restants:
                resultats.append(", ".join(j.nom for j in restants) + " : mise perdue (× 0)")
            Message.afficher(self.parent, "Le podium", "\n\n".join(resultats),
                             "troupeau", SAPIN, 2)

    def mini_jeux(self, type_jeu):
        """Fait participer les volontaires (50 points chacun), puis attribue le pot."""
        joueurs = self.gestion_joueurs.joueurs

        images = []
        if type_jeu == "image floue":       # vérifié avant de faire payer
            images = images_mystere.lister_images()
            if not images:
                Message.afficher(self.parent, "Aucune image",
                                 "Ajoutez des images dans le dossier « image ».", "pingouin")
                return

        selection = SelectionParticipants(self.parent, type_jeu, joueurs)
        selection.exec()
        selection.timer.stop()
        participants = selection.participants
        if not participants:
            Message.afficher(self.parent, "Mini-jeu", "Personne ne participe : annulé.", "pingouin")
            return

        for joueur in participants:
            joueur.retirer_points(50)
        self.mises = {j: (50 if j in participants else 0) for j in joueurs}
        self.actualiser_scores()
        pot = len(participants) * 50 + 200

        if type_jeu == "calcul mental":
            fenetre = CalculMental(self.parent, participants, joueurs, pot)
        elif type_jeu == "memory":
            fenetre = Memory(self.parent, participants, joueurs, pot)
        elif type_jeu == "image floue":
            fichier = images_mystere.choisir_image(images, self.images_vues)
            try:
                fenetre = ImageFloue(self.parent, participants, joueurs, pot, fichier)
            except OSError:                 # fichier abîmé : on rembourse
                Message.afficher(self.parent, "Image illisible",
                                 f"Impossible d'ouvrir « {fichier.name} ».", "pingouin")
                fenetre = None
        else:
            fenetre = MiniJeu(self.parent, type_jeu, participants, joueurs, pot,
                              self.quizz_musique)
        if fenetre:
            fenetre.exec()
        gagnants = fenetre.gagnants if fenetre else None
        self.mises = {j: 0 for j in joueurs}

        if gagnants is None:                # abandon : on rembourse
            for joueur in participants:
                joueur.ajouter_points(50)
            self.actualiser_scores()
            return

        if not gagnants:                    # personne n'a trouvé : mises perdues
            self.actualiser_scores()
            Message.afficher(self.parent, "Mini-jeu terminé",
                             "Personne ne gagne : les mises sont perdues.", "pingouin")
            return

        part = pot / len(gagnants)
        for gagnant in gagnants:
            gagnant.ajouter_points(part)
        self.actualiser_scores()
        noms = ", ".join(j.nom for j in gagnants)
        message = (f"{noms} remporte {pot} points !" if len(gagnants) == 1
                   else f"Égalité : {noms}\nChacun reçoit {part:g} points.")
        Message.afficher(self.parent, "Mini-jeu terminé", message, "traineau", SAPIN, 2)
