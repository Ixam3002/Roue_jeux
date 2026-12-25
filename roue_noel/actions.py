"""Actions déclenchées selon la case obtenue (question, jeux de hasard, mini-jeux…)."""

from roue_noel import estimation, images_mystere
from roue_noel.dialogues import RETOUR, ROUGE, SAPIN, Dialogue, Message
from roue_noel.lecture_sons import sons
from roue_noel.mini_jeux import ImageFloue, Memory, MiniJeu, SelectionParticipants, SouvienToi
from roue_noel.questions import BanqueQuestions
from roue_noel.quizz_musique import QuizzMusique
from roue_noel.regles import (
    GAINS_HASARD,
    JEUX_HASARD,
    MINI_JEUX,
    NIVEAUX,
    POINTS_LETTRE_QUESTION,
    points_par_lettre,
)

MISE_MINI_JEU = 50
POT_BASE_MINI_JEU = 200
GAIN_MODAL_MIN = 300        # en dessous, le gain s'affiche dans la barre d'état (pas de fenêtre)


class GestionActions:
    def __init__(self, parent, gestion_joueurs, actualiser_scores, historique):
        self.parent = parent
        self.gestion_joueurs = gestion_joueurs
        self.actualiser_scores = actualiser_scores
        self.historique = historique
        self.mises = {joueur: 0 for joueur in gestion_joueurs.joueurs}
        self.banque_questions = BanqueQuestions(historique)
        self.banque_estimations = estimation.charger()
        self.quizz_musique = QuizzMusique()

    def _statut(self, message):
        self.parent.afficher_statut(message)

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

    def choisir_lettre(self, voyelle_autorisee, apres_question=False, case=""):
        """Affiche l'alphabet cliquable. None = le joueur renonce."""
        joueur = self.gestion_joueurs.actuel
        quoi = "une voyelle ou une consonne" if voyelle_autorisee else "une consonne (voyelles grisées)"
        consigne = f"{joueur.nom}, clique sur {quoi} :"
        if case.isdigit():
            consigne = f"Case {case} points par lettre.\n{consigne}"
        if apres_question:
            consigne = (f"Bonne réponse ! {consigne}\n"
                        f"+ {POINTS_LETTRE_QUESTION} points à chaque apparition.")
        return Dialogue.lettre(self.parent, "L'énigme", consigne, voyelle_autorisee, "lapin")

    def calcul_point(self, case, question, lettres_trouvees):
        gain = lettres_trouvees * points_par_lettre(case, question)
        joueur = self.gestion_joueurs.actuel
        joueur.ajouter_points(gain)
        self.actualiser_scores()
        if gain:
            self._annoncer_gain(joueur, gain)

    def _annoncer_gain(self, joueur, gain):
        if gain < GAIN_MODAL_MIN:               # petit gain : pas de fenêtre en plus
            self._statut(f"{joueur.nom} : + {gain:g} points")
            return
        titre, texte, image, fete = (
            ("+ {p} points !", "Bravo {n}, joli lancer !", "renne", 0) if gain < 400 else
            ("Super ! + {p} points", "{n}, tout le troupeau t'applaudit !", "troupeau", 1)
            if gain < 800 else
            ("JACKPOT ! + {p} points", "Incroyable {n} ! Le Père Noël t'a gâté !", "traineau", 2))
        Message.afficher(self.parent, titre.format(p=f"{gain:g}"), texte.format(n=joueur.nom),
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
        """Niveau au choix, puis question et réponse dans la même fenêtre. True si correcte."""
        niveau = None
        while niveau is None:
            niveau = Dialogue.choix(
                self.parent, f"Question pour {joueur.nom}",
                f"{joueur.nom}, choisis la difficulté :",
                [(f"{libelle} (+{points})", cle, couleur) for (cle, (libelle, points)), couleur
                 in zip(NIVEAUX.items(), (SAPIN, "#B45309", ROUGE))], "lutin")
        libelle, points = NIVEAUX[niveau]
        theme, question, reponse = self.banque_questions.tirage_question(niveau)
        correcte = Dialogue.question(self.parent, f"{libelle} : {points} points",
                                     f"{theme}\n\n{question}", reponse)
        if not correcte:
            sons.jouer_effet("perdu")
            self._statut(f"Réponse fausse : c'était « {reponse} »")
            return False
        joueur.ajouter_points(points)
        self.actualiser_scores()
        self._statut(f"Bonne réponse ! + {points} points")
        return True

    # ---------- jeux de hasard ----------

    def _recueillir_mises(self, type_jeu, joueurs):
        """Une mise par joueur, avec retour possible vers le joueur précédent, y compris depuis
        la confirmation finale. None = annulé."""
        mises, i = {}, 0
        while True:
            if i >= len(joueurs):                   # tout le monde a misé : confirmation
                resume = "\n".join(f"{j.nom} : {mises[j]:g} points" for j in joueurs)
                choix = Dialogue.choix(
                    self.parent, type_jeu.capitalize(), f"Les mises :\n\n{resume}",
                    [("Lancer le jeu", "ok", SAPIN), ("← Retour", RETOUR, "#B45309"),
                     ("Annuler", "annuler", "#475569")], "cadeau")
                if choix == "ok":
                    return mises
                if choix == "annuler":
                    return None
                if choix == RETOUR:
                    i = len(joueurs) - 1            # on reprend la mise du dernier joueur
                    self.mises[joueurs[i]] = 0
                    self.actualiser_scores()
                continue                            # Échap : on redemande
            joueur = joueurs[i]
            consigne = f"{joueur.nom}, ajuste ta mise.\nTon score : {joueur.score:g} points"
            mise = Dialogue.mise(self.parent, type_jeu.capitalize(), consigne, joueur.score,
                                 "cadeau", retour=i > 0, depart=mises.get(joueur, 0))
            if mise is None:
                return None
            if mise == RETOUR:
                i -= 1
                self.mises[joueurs[i]] = 0
            else:
                mises[joueur] = self.mises[joueur] = mise
                i += 1
            self.actualiser_scores()

    def jeux_hasard(self, type_jeu):
        """Organise les mises, puis distribue les gains selon le classement."""
        joueurs = self.gestion_joueurs.joueurs
        mises = self._recueillir_mises(type_jeu, joueurs)
        if mises is None:
            self.mises = {j: 0 for j in joueurs}
            self.actualiser_scores()
            Message.afficher(self.parent, "Jeu annulé",
                             "Aucune mise n'a été retirée.", "pingouin")
            return

        for joueur, mise in mises.items():
            joueur.retirer_points(mise)
        self.actualiser_scores()

        if type_jeu == "estimation":
            classement = self._jouer_estimation(joueurs)
        else:
            classement = self._classement_manuel(joueurs)
        self._distribuer_gains(mises, classement, joueurs)

    def _classement_manuel(self, joueurs):
        """Le groupe désigne qui a fini premier, deuxième, troisième. [(place, joueur)]."""
        restants, classement = list(joueurs), []
        for place, (nom_place, _mult) in enumerate(GAINS_HASARD):
            if not restants:
                break
            gagnant = Dialogue.joueur(
                self.parent, "Résultat du jeu", f"Qui a fini {nom_place} ?", restants, joueurs,
                "troupeau", annuler="Interrompre")
            if gagnant is None:
                Message.afficher(self.parent, "Classement interrompu",
                                 "Les mises sont perdues pour les joueurs non classés.",
                                 "pingouin")
                break
            restants.remove(gagnant)
            classement.append((place, gagnant))
        return classement

    def _jouer_estimation(self, joueurs):
        """Chacun donne son estimation ; le plus proche gagne. [(place, joueur)]."""
        sujet = estimation.tirer(self.banque_estimations, self.historique)
        unite = sujet["unite"]
        estimations = {}
        for joueur in joueurs:
            while True:
                saisie = Dialogue.saisie(
                    self.parent, "Estimation",
                    f"{sujet['question']}\n\n{joueur.nom}, ton estimation (en {unite}) :", "bonhomme")
                if saisie is None:              # le joueur renonce : il perd sa mise
                    break
                nombre = estimation.lire_nombre(saisie)
                if nombre is not None:
                    estimations[joueur] = nombre
                    break
        reel = sujet["valeur"]
        classement = estimation.classer(reel, estimations)
        lignes = [f"Réponse : {estimation.formater(reel, unite)}", ""]
        for place, joueur, ecart in classement:
            lignes.append(f"{joueur.nom} : {estimation.formater(estimations[joueur], unite)} "
                          f"(écart {estimation.formater(ecart, unite)})")
        for joueur in joueurs:
            if joueur not in estimations:
                lignes.append(f"{joueur.nom} : pas d'estimation")
        Message.afficher(self.parent, "Estimation : la réponse", "\n".join(lignes), "bonhomme", SAPIN)
        return [(place, joueur) for place, joueur, _ecart in classement]

    def _distribuer_gains(self, mises, classement, joueurs):
        resultats, classes = [], set()
        for place, joueur in classement:
            if place >= len(GAINS_HASARD):
                continue
            nom_place, multiplicateur = GAINS_HASARD[place]
            gain = mises[joueur] * multiplicateur
            joueur.ajouter_points(gain)
            classes.add(joueur)
            resultats.append(f"{nom_place.capitalize()} : {joueur.nom}\n"
                             f"mise {mises[joueur]:g} × {multiplicateur:g} = {gain:g} points")
        perdants = [j for j in joueurs if j not in classes]

        self.mises = {j: 0 for j in joueurs}
        self.actualiser_scores()
        if resultats:
            if perdants:
                resultats.append(", ".join(j.nom for j in perdants) + " : mise perdue (× 0)")
            sons.jouer_effet("bravo")
            Message.afficher(self.parent, "Le podium", "\n\n".join(resultats),
                             "troupeau", SAPIN, 2)

    # ---------- mini-jeux ----------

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
            joueur.retirer_points(MISE_MINI_JEU)
        self.mises = {j: (MISE_MINI_JEU if j in participants else 0) for j in joueurs}
        self.actualiser_scores()
        pot = len(participants) * MISE_MINI_JEU + POT_BASE_MINI_JEU

        if type_jeu == "souviens toi":
            fenetre = SouvienToi(self.parent, participants, joueurs, pot)
        elif type_jeu == "memory":
            fenetre = Memory(self.parent, participants, joueurs, pot)
        elif type_jeu == "image floue":
            fichier = images_mystere.choisir_image(images, self.historique)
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
                joueur.ajouter_points(MISE_MINI_JEU)
            self.actualiser_scores()
            return

        if not gagnants:                    # personne n'a trouvé : mises perdues
            self.actualiser_scores()
            sons.jouer_effet("perdu")
            Message.afficher(self.parent, "Mini-jeu terminé",
                             "Personne ne gagne : les mises sont perdues.", "pingouin")
            return

        part = pot / len(gagnants)
        for gagnant in gagnants:
            gagnant.ajouter_points(part)
        self.actualiser_scores()
        noms = ", ".join(j.nom for j in gagnants)
        sons.jouer_effet("bravo")
        message = (f"{noms} remporte {pot} points !" if len(gagnants) == 1
                   else f"Égalité : {noms}\nChacun reçoit {part:g} points.")
        Message.afficher(self.parent, "Mini-jeu terminé", message, "traineau", SAPIN, 2)
