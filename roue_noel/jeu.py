"""Déroulement d'une partie : tours, manches, énigme, sauvegarde."""

from __future__ import annotations

import random

from roue_noel import enigmes, sauvegarde
from roue_noel.actions import GestionActions
from roue_noel.case_alea import equilibrage_case
from roue_noel.dialogues import SAPIN, Dialogue, Message
from roue_noel.interface import Interface
from roue_noel.joueur import GestionJoueurs
from roue_noel.lecture_sons import sons
from roue_noel.regles import (
    ANNONCES_MANCHE,
    BONUS_REPONSE,
    CASES_MANCHES,
    JEUX_HASARD,
    MINI_JEUX,
    PENALITE_ENIGME,
    POINTS_PAR_MANCHE,
    Enigme,
    manche_suivante,
    meme_phrase,
)
from roue_noel.tirage import Historique

DELAI_PROPOSITION = 10      # secondes pour décider de proposer une réponse (sinon : non)


def _compteurs_initiaux(cases: list[str]) -> dict[str, int]:
    """Nombre de fois où chaque jeu de la roue est déjà tombé (manches 2 et 3)."""
    return {c: 0 for c in dict.fromkeys(cases) if c in JEUX_HASARD or c in MINI_JEUX}


class Jeu:
    def __init__(self, noms_joueurs=None, etat=None, historique=None,
                 fichier_sauvegarde=sauvegarde.FICHIER, manche=1, score_depart=0):
        """Nouvelle partie (`noms_joueurs`) ou partie reprise (`etat`, lu par sauvegarde.lire).

        `manche` et `score_depart` servent à tester : on démarre directement à la manche voulue.
        `fichier_sauvegarde=None` désactive la sauvegarde."""
        self.fichier_sauvegarde = fichier_sauvegarde
        self.historique = historique or Historique()
        self.banque_enigmes = enigmes.charger()
        self.partie_terminee = False
        self.consonnes_annoncees = False

        if etat:
            self.gestion_joueurs = GestionJoueurs.depuis_etat(etat)
            self.numero_manche, self.numero_tour = etat["manche"], etat["tour"]
            self.cases = {int(m): list(c) for m, c in etat["cases"].items()}
            self.compteurs = {int(m): dict(c) for m, c in etat["compteurs"].items()}
            donnees = etat["enigme"]
            self.enigme = Enigme(donnees["theme"], donnees["phrase"], donnees["proposees"])
            tout_reveler = etat.get("tout_reveler", False)
            self.consonnes_annoncees = etat.get("consonnes_annoncees", False)
        else:
            self.gestion_joueurs = GestionJoueurs(noms_joueurs)
            random.shuffle(self.gestion_joueurs.joueurs)
            for joueur in self.gestion_joueurs.joueurs:
                joueur.score = score_depart
            self.numero_manche, self.numero_tour = manche, 1
            self.cases = {m: list(c) for m, c in CASES_MANCHES.items()}
            self.compteurs = {m: _compteurs_initiaux(c) for m, c in CASES_MANCHES.items() if m > 1}
            self.enigme = self._nouvelle_enigme()
            tout_reveler = False

        self.interface = Interface(self.cases[self.numero_manche], self.gestion_joueurs,
                                   self.apres_rotation, self.proposer_reponse_bouton, self.enigme)
        self.interface.tout_reveler = tout_reveler
        self.actions = GestionActions(self.interface, self.gestion_joueurs,
                                      self.interface.actualiser_scores, self.historique)
        self.interface.lier_gestion_actions(self.actions)

        if not etat and manche == 1:
            self._annoncer_ordre_joueurs()
        sons.jouer_effet("debut_manche")
        self._annoncer_tour()
        self.sauvegarder()

    # ---------- énigme et sauvegarde ----------

    def _nouvelle_enigme(self) -> Enigme:
        theme, phrase = enigmes.enigme_alea(self.banque_enigmes, self.historique)
        return Enigme(theme, phrase)

    def etat(self) -> dict:
        return {
            **self.gestion_joueurs.etat(),
            "manche": self.numero_manche, "tour": self.numero_tour,
            "cases": self.cases, "compteurs": self.compteurs,
            "enigme": {"theme": self.enigme.theme, "phrase": self.enigme.phrase,
                       "proposees": self.enigme.proposees},
            "tout_reveler": self.interface.tout_reveler,
            "consonnes_annoncees": self.consonnes_annoncees,
        }

    def sauvegarder(self) -> None:
        if self.partie_terminee or not self.fichier_sauvegarde:
            return
        try:
            sauvegarde.ecrire(self.etat(), self.fichier_sauvegarde)
        except OSError:
            pass            # sauvegarde impossible : la partie continue quand même

    # ---------- annonces ----------

    def _annoncer_ordre_joueurs(self):
        ordre = "\n".join(f"{i}. {j.nom}" for i, j in enumerate(self.gestion_joueurs.joueurs, 1))
        Message.afficher(self.interface, "Manche question : bonne chance à tous !",
                         f"Ordre de passage tiré au sort :\n\n{ordre}", "troupeau", SAPIN)

    def _annoncer_tour(self):
        self.interface.afficher_statut(
            f"Manche {self.numero_manche}, tour {self.numero_tour}. "
            f"Au tour de {self.gestion_joueurs.actuel.nom}.")

    # ---------- un tour ----------

    def lancer_case(self, case):
        """Test : joue directement une case (jeu de hasard ou mini-jeu), sans tourner la roue."""
        self.interface.occupe = True
        try:
            self.actions.executer(case)
        finally:
            self.interface.occupe = False

    def apres_rotation(self, index_case):
        """Fin de rotation : on traite la case obtenue puis on passe au suivant."""
        cases = self.cases[self.numero_manche]
        if self.partie_terminee or not 0 <= index_case < len(cases):
            return
        self.interface.occupe = True
        try:
            case = cases[index_case]
            joueur = self.gestion_joueurs.actuel
            if case in self.compteurs.get(self.numero_manche, {}):
                self.compteurs[self.numero_manche][case] += 1
            self.interface.afficher_statut(f"{joueur.nom} est tombé sur : {case}")
            conso, voyelle, question, echange = self.actions.executer(case)

            if (conso or voyelle) and question:
                lettre = self.actions.choisir_lettre(voyelle, apres_question=(case == "question"),
                                                     case=case)
                trouvees, consonnes_trouvees = (
                    self.interface.reveler_lettre(lettre) if lettre else (0, False))
                if lettre and not trouvees:
                    sons.jouer_effet("perdu")
                    self.interface.afficher_statut(f"Pas de nouvelle lettre « {lettre.upper()} ».")

                if echange:
                    if trouvees:
                        self.actions.echanger(joueur)
                else:
                    self.actions.calcul_point(case, question, trouvees)

                if consonnes_trouvees and not self.consonnes_annoncees:
                    self.consonnes_annoncees = True
                    Message.afficher(self.interface, "Bravo !",
                                     "Toutes les consonnes ont été trouvées !", "lutin")

                if lettre and Dialogue.oui_non(
                        self.interface, "Proposition",
                        f"{joueur.nom}, veux-tu faire une proposition pour la phrase ?\n"
                        f"(sans réponse, ce sera « non »)", "lutin", delai=DELAI_PROPOSITION):
                    if self.proposer_reponse():
                        return              # manche gagnée : tout est déjà remis à zéro
            self.tour_suivant()
        finally:
            if not self.partie_terminee:
                self.interface.occupe = False

    def tour_suivant(self):
        self.gestion_joueurs.joueur_suivant()
        self.numero_tour += 1

        # Rééquilibrage des cases pour les manches 2 et 3
        compteurs = self.compteurs.get(self.numero_manche)
        if compteurs:
            nouvelles = equilibrage_case(self.cases[self.numero_manche], compteurs,
                                         self.numero_tour, seuil_ecart=1)
            self.cases[self.numero_manche] = nouvelles
            self.interface.changer_cases(nouvelles)     # la roue affichée suit la liste jouée

        self._annoncer_tour()
        self.sauvegarder()

    # ---------- énigme ----------

    def proposer_reponse_bouton(self):
        """Clic sur « Proposer la réponse » (en dehors d'un tour de roue)."""
        self.interface.occupe = True
        try:
            self.proposer_reponse()
        finally:
            if not self.partie_terminee:
                self.interface.occupe = False

    def proposer_reponse(self) -> bool:
        """Le joueur courant propose la phrase. True si trouvée (la manche est alors terminée).
        Une proposition fausse ou annulée coûte des points."""
        if self.partie_terminee:
            return False
        joueur = self.gestion_joueurs.actuel
        reponse = Dialogue.saisie(self.interface, "La devinette",
                                  f"{joueur.nom}, quelle est la phrase ?", "lutin")
        if reponse is None or not meme_phrase(reponse, self.enigme.phrase):
            motif = "Proposition annulée." if reponse is None else "La réponse n'est pas correcte."
            joueur.retirer_points(PENALITE_ENIGME)
            self.interface.actualiser_scores()
            sons.jouer_effet("perdu")
            Message.afficher(self.interface, "Perdu", f"{motif}\n− {PENALITE_ENIGME} points",
                             "pingouin")
            self.sauvegarder()
            return False
        self.interface.reveler_phrase()
        bonus = BONUS_REPONSE[self.numero_manche]
        joueur.ajouter_points(bonus)
        self.interface.actualiser_scores()
        sons.jouer_effet("enigme_trouvee")
        Message.afficher(self.interface, "Bravo !",
                         f"{joueur.nom} a trouvé : {self.enigme.phrase}\n+ {bonus} points",
                         "traineau", SAPIN, 2)
        self.passer_manche()
        return True

    # ---------- manches ----------

    def _formater_classement(self):
        rangs = {1: "1er", 2: "2e", 3: "3e"}
        return "\n".join(f"{rangs.get(i, f'{i}e')} : {j.nom} ({j.score:g} points)"
                         for i, j in enumerate(self.gestion_joueurs.classement(), 1))

    def passer_manche(self):
        """Fin de manche : suite, manche à refaire ou fin de la partie (une seule fenêtre)."""
        classement = self._formater_classement()
        suivante = manche_suivante(self.numero_manche)
        if suivante is None:
            texte = f"Classement final :\n\n{classement}"
            options = [("Terminer la partie", "fin", SAPIN),
                       (f"Refaire la manche {self.numero_manche}", "refaire", "#B45309")]
        else:
            titre, details = ANNONCES_MANCHE[suivante]
            texte = f"Classement de la manche :\n\n{classement}\n\nProchaine manche : {titre}\n{details}"
            options = [("Manche suivante", "suite", SAPIN),
                       ("Refaire cette manche", "refaire", "#B45309")]
        choix = None
        while choix is None:        # Échap ne ferme pas : il faut choisir
            choix = Dialogue.choix(self.interface, f"Fin de la manche {self.numero_manche}",
                                   texte, options, "troupeau")

        if choix == "fin":
            self.partie_terminee = True
            self.interface.occupe = True
            self.interface.afficher_statut("Partie terminée ! Joyeux Noël !")
            if self.fichier_sauvegarde:
                sauvegarde.supprimer(self.fichier_sauvegarde)
            sons.jouer_effet("bravo")
            Message.afficher(self.interface, "Joyeux Noël !",
                             f"Merci d'avoir joué !\n\n{classement}", "troupeau", SAPIN, 2)
            return

        if choix == "suite":
            self.numero_manche = suivante
        for joueur in self.gestion_joueurs.joueurs:
            joueur.ajouter_points(POINTS_PAR_MANCHE)
        self.numero_tour = 1
        self.gestion_joueurs.joueur_suivant()       # un autre joueur ouvre la manche
        self.cases[self.numero_manche] = list(CASES_MANCHES[self.numero_manche])
        if self.numero_manche in self.compteurs:
            self.compteurs[self.numero_manche] = _compteurs_initiaux(CASES_MANCHES[self.numero_manche])
        self.consonnes_annoncees = False
        self.enigme = self._nouvelle_enigme()
        self.interface.reinitialiser_pour_manche(self.cases[self.numero_manche], self.enigme)
        sons.jouer_effet("debut_manche")
        self._annoncer_tour()
        self.sauvegarder()
