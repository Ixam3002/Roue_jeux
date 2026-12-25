"""Interface du jeu vue par la logique : transmet l'état de la partie au QML."""

from __future__ import annotations

from PySide6.QtCore import QObject, QTimer

from roue_noel.couleurs import couleur_joueur
from roue_noel.lecture_sons import sons
from roue_noel.pont import FenetreFermee, pont
from roue_noel.roue import Roue


class _Horloge:
    """Fournit à la roue la méthode after() dont elle a besoin."""

    def after(self, delai, fonction):
        QTimer.singleShot(delai, fonction)


class Interface(QObject):

    def __init__(self, cases, gestion_joueurs, callback_manche, callback_reponse, enigme):
        super().__init__()
        self.pont = pont()
        self.gestion_joueurs = gestion_joueurs
        self.callback_manche = callback_manche
        self.callback_reponse = callback_reponse
        self.gestion_actions = None
        self.manche = self.tour = 1
        self._version_roue = 0
        self._roue_armee = False
        self.cases_texte = []
        self.reinitialiser_pour_manche(cases, enigme)
        self.pont.rouePressee.connect(self._presser)
        self.pont.roueRelachee.connect(self._relacher)
        self.pont.propositionDemandee.connect(self._proposer)

    # ---------- état ----------

    @property
    def occupe(self) -> bool:
        """Vrai pendant qu'un tour est en cours."""
        return self.pont.valeur("occupe")

    @occupe.setter
    def occupe(self, valeur: bool) -> None:
        self.pont.changer(occupe=valeur)

    @property
    def tout_reveler(self) -> bool:
        return self._tout_reveler

    @tout_reveler.setter
    def tout_reveler(self, valeur: bool) -> None:
        self._tout_reveler = valeur
        self.actualiser_enigme()

    def lier_gestion_actions(self, gestion_actions):
        self.gestion_actions = gestion_actions
        self.actualiser_scores()

    def reinitialiser_pour_manche(self, cases, enigme):
        sons.arreter_effet("chargement")
        sons.arreter_effet("tourner_roue")
        self.enigme = enigme
        self.tout_reveler = False
        self.roue = Roue(root=_Horloge(), nombre_cases=len(cases), dessiner_roue=self._tourner,
                         actualiser_jauge=self.actualiser_jauge, afficher_statut=self.afficher_statut,
                         fin_rotation=self._fin_rotation)
        self._roue_armee = False
        self.changer_cases(cases)
        self.pont.changer(angle=0.0, tourne=False, elan=0.0)

    def changer_cases(self, cases):
        """Redessine la roue avec de nouvelles cases, sans toucher à la manche."""
        if list(cases) == self.cases_texte:
            return
        self.cases_texte = list(cases)
        if self.pont.images:
            self.pont.images.cases = self.cases_texte
        self._version_roue += 1
        # l'identité entre dans l'adresse : le QML ne doit pas ressortir une ancienne roue de son cache
        self.pont.changer(nbCases=len(self.cases_texte),
                          imageRoue=f"image://noel/roue/{id(self)}-{self._version_roue}")

    def reveler_lettre(self, lettre):
        trouvees = self.enigme.proposer(lettre)
        self.actualiser_enigme()
        if trouvees:
            sons.jouer_effet("bravo")
        return trouvees, self.enigme.toutes_consonnes_trouvees()

    def reveler_phrase(self):
        """Dévoile toutes les lettres (réponse trouvée)."""
        self.tout_reveler = True

    # ---------- vers le QML ----------

    def actualiser_enigme(self):
        """Les lettres cachées ne sont jamais envoyées au QML."""
        mots = []
        for mot in self.enigme.phrase.split():
            vues = [self._tout_reveler or self.enigme.visible(c) for c in mot]
            mots.append([{"visible": v, "signe": not c.isalnum(), "lettre": c.upper() if v else ""}
                         for c, v in zip(mot, vues)])
        self.pont.changer(enigme={"theme": self.enigme.theme, "mots": mots,
                                  "proposees": list(self.enigme.proposees)})

    def actualiser_scores(self):
        mises = self.gestion_actions.mises if self.gestion_actions else {}
        actuel = self.gestion_joueurs.index_actuel
        self.pont.changer(enPartie=True, joueurs=[
            {"nom": j.nom, "score": float(j.score), "couleur": couleur_joueur(i),
             "mise": float(mises.get(j, 0)), "actif": i == actuel}
            for i, j in enumerate(self.gestion_joueurs.joueurs)])

    def afficher_tour(self, manche, tour):
        self.pont.changer(manche=manche, tour=tour)
        self.actualiser_scores()

    def actualiser_jauge(self, progression):
        self.pont.changer(elan=max(0.0, min(float(progression), 1.0)))

    def afficher_statut(self, message):
        self.pont.changer(statut=message)

    def _tourner(self):
        self.pont.changer(angle=float(self.roue.angle_total))

    # ---------- actions du joueur ----------

    def _presser(self):
        if self.occupe or self.roue.rotation_en_cours:
            return
        self._roue_armee = True
        self.roue.commencer()
        self.pont.changer(tourne=True)
        sons.jouer_effet("chargement", facteur_reduction_son=50)    # tant que le clic est maintenu

    def _relacher(self):
        if not self._roue_armee:
            return
        self._roue_armee = False
        sons.arreter_effet("chargement")
        self.roue.arreter()
        sons.jouer_effet("tourner_roue")

    def _fin_rotation(self, index_case):
        sons.arreter_effet("tourner_roue")
        self.pont.changer(tourne=False)
        try:
            self.callback_manche(index_case)
        except FenetreFermee:
            pass                        # le jeu se ferme : rien à terminer

    def _proposer(self):
        if self.occupe or self.roue.rotation_en_cours:
            return
        try:
            self.callback_reponse()
        except FenetreFermee:
            pass
