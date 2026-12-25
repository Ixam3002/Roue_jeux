"""Pont entre la logique du jeu (Python) et l'interface (QML).

Le QML lit les propriétés de `pont` et appelle ses slots. Côté Python, `demander()` ouvre une
fenêtre et attend la réponse, sans figer les animations : la logique du jeu reste linéaire.
"""

from __future__ import annotations

from PySide6.QtCore import Property, QEventLoop, QObject, QTimer, Signal, Slot

from roue_noel.couleurs import couleur_jauge
from roue_noel.lecture_sons import sons


class FenetreFermee(Exception):
    """La fenêtre principale a été fermée pendant qu'on attendait une réponse."""


def _propriete(type_qml, nom, signal):
    """Propriété QML en lecture seule, modifiée depuis Python par `pont.changer(nom=…)`."""
    return Property(type_qml, lambda self: self._valeurs[nom], notify=signal)


class Pont(QObject):
    partieChangee = Signal()
    enigmeChangee = Signal()
    statutChange = Signal()
    elanChange = Signal()
    angleChange = Signal()
    roueChangee = Signal()
    occupeChange = Signal()
    fenetreChangee = Signal()
    jeuChange = Signal()
    sonChange = Signal()
    fete = Signal(int)                  # confettis : 1 (un peu) ou 2 (beaucoup)
    ecranChange = Signal()
    animationsChange = Signal()

    # demandes de l'utilisateur, écoutées par l'interface Python
    rouePressee = Signal()
    roueRelachee = Signal()
    propositionDemandee = Signal()
    boutonJeu = Signal(str)
    pleinEcranDemande = Signal(bool)
    animationsReglees = Signal(int)     # choix fait dans les réglages (à mémoriser)

    SIGNAUX = {
        "enPartie": "partieChangee", "joueurs": "partieChangee", "manche": "partieChangee",
        "tour": "partieChangee", "enigme": "enigmeChangee", "statut": "statutChange",
        "elan": "elanChange", "angle": "angleChange", "nbCases": "roueChangee",
        "imageRoue": "roueChangee", "occupe": "occupeChange", "tourne": "occupeChange",
        "jeu": "jeuChange",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._valeurs = {
            "enPartie": False, "joueurs": [], "manche": 1, "tour": 1, "enigme": {}, "statut": "",
            "elan": 0.0, "angle": 0.0, "nbCases": 15, "imageRoue": "", "occupe": False,
            "tourne": False, "jeu": {},
        }
        self._fenetres: list[dict] = []         # la dernière est au premier plan
        self._boucles: list[QEventLoop] = []
        self._reponse = None
        self._numero = 0
        self.fermee = False
        # posés par l'application (application.py)
        self.images = None
        self.curseurs = None                    # {cliquable: QCursor}
        self.sans_3d = False
        self.plein_ecran = False
        self.niveau_animations = 2
        self.demonstration = ""                 # --animation NOM : la seule animation à jouer, en boucle

    # ---------- état lu par le QML ----------

    enPartie = _propriete(bool, "enPartie", partieChangee)
    joueurs = _propriete("QVariantList", "joueurs", partieChangee)
    manche = _propriete(int, "manche", partieChangee)
    tour = _propriete(int, "tour", partieChangee)
    enigme = _propriete("QVariantMap", "enigme", enigmeChangee)
    statut = _propriete(str, "statut", statutChange)
    elan = _propriete(float, "elan", elanChange)
    angle = _propriete(float, "angle", angleChange)
    nbCases = _propriete(int, "nbCases", roueChangee)
    imageRoue = _propriete(str, "imageRoue", roueChangee)
    occupe = _propriete(bool, "occupe", occupeChange)
    tourne = _propriete(bool, "tourne", occupeChange)
    jeu = _propriete("QVariantMap", "jeu", jeuChange)

    couleurElan = Property(str, lambda self: couleur_jauge(self._valeurs["elan"]), notify=elanChange)
    fenetre = Property("QVariantMap", lambda self: self._fenetres[-1] if self._fenetres else {},
                       notify=fenetreChangee)
    logiciel = Property(bool, lambda self: self.sans_3d, constant=True)
    pleinEcran = Property(bool, lambda self: self.plein_ecran, notify=ecranChange)
    demo = Property(str, lambda self: self.demonstration, constant=True)
    animations = Property(int, lambda self: self.niveau_animations, notify=animationsChange)
    sonActif = Property(bool, lambda self: sons.actif, notify=sonChange)
    volumeMusique = Property(float, lambda self: sons.volume_musique, notify=sonChange)
    volumeEffets = Property(float, lambda self: sons.volume_effets, notify=sonChange)

    def valeur(self, nom):
        return self._valeurs[nom]

    def changer(self, **valeurs) -> None:
        """Modifie des propriétés et prévient le QML (un seul signal par groupe)."""
        signaux = []
        for nom, valeur in valeurs.items():
            if self._valeurs[nom] != valeur:
                self._valeurs[nom] = valeur
                if self.SIGNAUX[nom] not in signaux:
                    signaux.append(self.SIGNAUX[nom])
        for signal in signaux:
            getattr(self, signal).emit()

    # ---------- fenêtres ----------

    def demander(self, fenetre: dict) -> dict | None:
        """Affiche une fenêtre et attend la réponse du QML (None : fermée sans répondre)."""
        if self.fermee:
            raise FenetreFermee
        self._numero += 1
        self._fenetres.append({"numero": self._numero, **fenetre})
        self._reponse = None
        self.fenetreChangee.emit()
        self.attendre()
        self._fenetres.pop()
        self.fenetreChangee.emit()
        reponse, self._reponse = self._reponse, None
        return reponse

    def attendre(self) -> None:
        """Laisse vivre l'interface jusqu'à `liberer()`."""
        boucle = QEventLoop()
        self._boucles.append(boucle)
        boucle.exec()
        self._boucles.remove(boucle)
        if self.fermee:
            self._fenetres.clear()
            raise FenetreFermee

    def liberer(self) -> None:
        if self._boucles:
            self._boucles[-1].quit()

    def fermer(self) -> None:
        """Fermeture de la fenêtre principale : on débloque tout ce qui attendait."""
        self.fermee = True
        for boucle in self._boucles:
            boucle.quit()

    @Slot(int, "QVariantMap")
    def repondre(self, numero, reponse):
        """`numero` évite qu'un double-clic réponde à la fenêtre suivante."""
        if self._fenetres and self._fenetres[-1]["numero"] == numero and self._reponse is None:
            self._reponse = dict(reponse)
            self.liberer()

    @Slot(int)
    def annuler(self, numero):
        if self._fenetres and self._fenetres[-1]["numero"] == numero and self._reponse is None:
            self.liberer()

    # ---------- actions de l'utilisateur ----------

    @Slot()
    def presserRoue(self):
        self.rouePressee.emit()

    @Slot()
    def relacherRoue(self):
        self.roueRelachee.emit()

    @Slot()
    def proposer(self):
        # différé : la réponse ouvre une fenêtre, on laisse d'abord le clic se terminer
        QTimer.singleShot(0, self.propositionDemandee.emit)

    @Slot(str)
    def cliquerJeu(self, identifiant):
        QTimer.singleShot(0, lambda: self.boutonJeu.emit(identifiant))

    @Slot(QObject, bool)
    def habiller(self, element, cliquable):
        """Pose le curseur de Noël sur un élément : moufle s'il est cliquable, sucre d'orge sinon."""
        if self.curseurs:
            element.setCursor(self.curseurs[cliquable])

    @Slot(str)
    def jouerSon(self, nom):
        sons.jouer_effet(nom)

    @Slot(str)
    def arreterSon(self, nom):
        sons.arreter_effet(nom)

    @Slot(bool, float, float)
    def reglerSon(self, actif, musique, effets):
        sons.set_volumes(musique, effets)
        if actif != sons.actif:
            sons.actif = actif
            if actif:
                sons.demarrer_musique()
            else:
                sons.arreter_musique()
        self.sonChange.emit()

    @Slot(int)
    def reglerAnimations(self, niveau):
        self.definir_animations(niveau)
        self.animationsReglees.emit(self.niveau_animations)

    def definir_animations(self, niveau: int) -> None:
        """0 aucune, 1 rares, 2 normales, 3 fréquentes, 4 festival."""
        niveau = max(0, min(int(niveau), 4))
        if niveau != self.niveau_animations:
            self.niveau_animations = niveau
            self.animationsChange.emit()

    @Slot()
    def basculerPleinEcran(self):
        self.pleinEcranDemande.emit(not self.plein_ecran)

    def signaler_ecran(self, plein: bool) -> None:
        if plein != self.plein_ecran:
            self.plein_ecran = plein
            self.ecranChange.emit()


_pont: Pont | None = None


def pont() -> Pont:
    """Le pont unique de l'application."""
    global _pont
    if _pont is None:
        _pont = Pont()
    return _pont
