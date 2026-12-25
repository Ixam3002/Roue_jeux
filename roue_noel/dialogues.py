"""Fenêtres de Noël en Qt : accueil, annonces (Message) et réponses (Dialogue)."""

import random

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFontMetrics, QPainter
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from roue_noel import dessins
from roue_noel import parchemin as deco
from roue_noel.outils_qt import ech, entier, lisser, pixmap, police, zone_ecran
from roue_noel.outils_qt import texte as ecrire

ROUGE, SAPIN, OR, NEIGE = "#B3122E", "#146B3A", "#F2C14E", "#F7FBFF"
CREME, ENCRE = "#FFF4DC", "#3A2310"
CONFETTIS = ["#FF4D4D", "#FFD23F", "#2FB8C6", "#4CC96B", "#B46BE0"]

# ---------- Tailles des polices (à modifier ici) ----------
TAILLE_TITRE = 35              # titre des fenêtres

# Informations
TAILLE_TEXTE = 32              # texte des annonces et des questions
TAILLE_TEXTE_LETTRE = 32       # consigne au-dessus de l'alphabet
TAILLE_TEXTE_MISE = 32         # consigne de la fenêtre de mise
TAILLE_MISE_ACTUELLE = 26      # « Mise actuelle : ... points »
TAILLE_LISTE_JOUEURS = 30      # liste des joueurs à l'accueil

# Zones de saisie
TAILLE_SAISIE = 25             # réponse du joueur
TAILLE_SAISIE_PRENOM = 30      # prénom à l'accueil

# Boutons
TAILLE_BOUTON = 25             # texte des boutons
TAILLE_LETTRE = 35             # lettres de l'alphabet
# ----------------------------------------------------------

# illustration : (fonction de dessins.py, largeur de base, largeur affichée)
IMAGES = {
    "renne": ("renne", 215, 180), "troupeau": ("renne", 215, 140),
    "pingouin": ("pingouin", 130, 100), "bonhomme": ("bonhomme", 150, 100),
    "lapin": ("lapin", 110, 100), "lutin": ("lutin", 170, 160),
    "cadeau": ("cadeau", 170, 160), "traineau": ("traineau", 470, 330),
}


def style_bouton(couleur, taille=TAILLE_BOUTON):
    taille = ech(taille)
    return (f"QPushButton {{background:{couleur}; color:{deco.encre_sur(couleur)};"
            f"border:2px solid {OR}; border-radius:18px; padding:8px 18px;"
            f"font-family:Georgia; font-size:{taille}px; font-weight:bold;}}"
            f"QPushButton:hover {{background:{deco.teinte(couleur, '#FFFFFF', .2)};}}"
            "QPushButton:disabled {background:#8D99AB; color:#FFFFFF;}")


def bouton(libelle, action, couleur=ROUGE):
    b = QPushButton(libelle)
    b.setStyleSheet(style_bouton(couleur))
    b.setCursor(Qt.PointingHandCursor)
    b.setAutoDefault(False)
    b.clicked.connect(lambda _=False: action())
    return b


def champ(taille=TAILLE_SAISIE):
    taille = ech(taille)
    c = QLineEdit()
    c.setAlignment(Qt.AlignCenter)
    c.setStyleSheet(f"background:{CREME}; color:{ENCRE}; border:2px solid {OR};"
                    f"border-radius:12px; padding:6px; font-family:Georgia; font-size:{taille}px;")
    return c


def etiquette(contenu, taille=TAILLE_TEXTE, couleur=ENCRE):
    e = QLabel(contenu)
    e.setWordWrap(True)
    e.setAlignment(Qt.AlignCenter)

    font = police(ech(taille))
    font.setBold(True)
    e.setFont(font)

    e.setStyleSheet(
        f"color:{couleur}; background:transparent;"
    )
    return e

class FenetreNoel(QDialog):
    """Boîte de dialogue : paysage, illustration animée et parchemin."""

    LARGEUR, BANDEAU = 700, 150      # LARGEUR : maximum, réduit sur les petits écrans
    HAUT_TEXTE = BANDEAU + 90      # sous le titre (dessiné de BANDEAU+44 à BANDEAU+84)
    BAS_TEXTE = 60                 # au-dessus du rouleau du bas

    def __init__(self, parent, titre, image, hauteur, couleur=ROUGE, fete=0):
        super().__init__(parent)
        self.setWindowTitle(titre)
        self.LARGEUR = largeur_dialogue(parent)
        self.titre, self.image, self.couleur, self.fete = titre, image, couleur, fete
        self.hauteur = hauteur          # hauteur minimale, ajustée à l'affichage
        self._dimensionnee = False

        self.sprites = []
        fonction, base, largeur = IMAGES[image]
        self.sprites = [pixmap(dessins.image(fonction, i, largeur / base)) for i in range(12)]

        self.pas = 0
        self.flocons = []
        self.confettis = [[random.uniform(10, self.LARGEUR - 10), random.uniform(-300, 0),
                           random.uniform(-1.5, 1.5), random.uniform(5, 10),
                           random.choice(CONFETTIS)] for _ in range(45 * fete)]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animer)
        self.timer.start(40)

        self.disposition = QVBoxLayout(self)
        marge = 75 if self.LARGEUR >= 650 else 55
        self.disposition.setContentsMargins(marge, self.HAUT_TEXTE, marge, self.BAS_TEXTE)
        self.disposition.setSpacing(8)

    def showEvent(self, evenement):
        if not self._dimensionnee:
            self._dimensionnee = True
            self._dimensionner()
        super().showEvent(evenement)

    def _dimensionner(self):
        """Agrandit la fenêtre selon son contenu réel, puis dessine le décor."""
        for widget in self.findChildren(QWidget):
            widget.ensurePolished()     # styles appliqués avant de mesurer
        self.disposition.activate()
        hauteur = max(self.hauteur, self.disposition.totalHeightForWidth(self.LARGEUR))

        zone = zone_ecran(self.parentWidget())      # on ne dépasse pas l'écran
        hauteur = min(hauteur, zone.height() - 40)             # 40 : barre de titre
        self.move(zone.left() + max(0, (zone.width() - self.LARGEUR) // 2),
                  zone.top() + max(0, (zone.height() - hauteur - 40) // 2))
        self.hauteur = hauteur
        self.setFixedSize(self.LARGEUR, hauteur)

        haut = self.BANDEAU + 30
        self.fond = pixmap(deco.fond(self.LARGEUR, hauteur, 1))
        self.rouleau = pixmap(deco.rouleau(self.LARGEUR - 90, hauteur - haut - 30, 1, deco.STYLE))
        self.pos_rouleau = (45 - deco.MARGE, haut - deco.MARGE)
        self.flocons = [[random.uniform(15, self.LARGEUR - 15), random.uniform(30, hauteur * .7),
                         random.choice([2, 3, 4])] for _ in range(30)]

    def _animer(self):
        self.pas += 1
        for f in self.flocons:
            f[1] += 1.2
            if f[1] > self.hauteur * .72:
                f[1] = 30
        for c in self.confettis:
            c[0] += c[2]
            c[1] += c[3]
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        p.drawPixmap(0, 0, self.fond)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(NEIGE))
        for x, y, t in self.flocons:
            p.drawEllipse(QRectF(x, y, t, t))
        p.drawPixmap(*[int(v) for v in self.pos_rouleau], self.rouleau)

        centre = self.LARGEUR / 2
        positions = (-150, 0, 150) if self.image == "troupeau" else (0,)
        for n, dx in enumerate(positions):
            s = self.sprites[(self.pas // 2 + n * 4) % 12]
            p.drawPixmap(int(centre + dx - s.width() / 2), int(self.BANDEAU + 4 - s.height()), s)

        ecrire(p, 80, self.BANDEAU + 44, self.LARGEUR - 160, 40, self.titre, TAILLE_TITRE, self.couleur)
        p.setPen(Qt.NoPen)
        for x, y, _dx, _dy, couleur in self.confettis:
            p.setBrush(QColor(couleur))
            p.drawRect(QRectF(x, y, 6, 8))
        p.end()


def largeur_dialogue(parent=None):
    """700 px au maximum, moins si l'écran est étroit."""
    return max(380, min(FenetreNoel.LARGEUR, zone_ecran(parent).width() - 40))


def _hauteur_texte(contenu, taille, parent=None):
    font = police(ech(taille))
    font.setBold(True)

    largeur = largeur_dialogue(parent) - 150

    zone = QFontMetrics(font).boundingRect(
        0, 0,
        largeur, 3000,
        entier(Qt.TextWordWrap) | entier(Qt.AlignCenter),
        contenu
    )
    return zone.height() + 15


class _Boite(FenetreNoel):
    """Texte, saisie facultative et boutons. `delai` : compte à rebours en secondes ;
    à zéro, la valeur `defaut` est choisie toute seule."""

    def __init__(self, parent, titre, contenu, image, boutons, saisie=False,
                 couleur=ROUGE, fete=0, parchemin=False, delai=0, defaut=None, contenu_max=None):
        taille = TAILLE_TEXTE
        self.par_ligne = 2 if any(len(b[0]) > 12 for b in boutons) else 3
        lignes = (len(boutons) + self.par_ligne - 1) // self.par_ligne
        hauteur = (self.BANDEAU + 170 + _hauteur_texte(contenu_max or contenu, taille, parent)
                   + (60 if saisie else 0) + lignes * 52)
        super().__init__(parent, titre, image, hauteur, couleur, fete)
        self.valeur = None

        self.texte = etiquette(contenu, taille)
        self.disposition.addWidget(self.texte, 1)
        self.champ = None
        if saisie:
            self.champ = champ()
            self.champ.returnPressed.connect(lambda: self.choisir(boutons[0][1]))
            self.disposition.addWidget(self.champ)

        self.grille = QGridLayout()
        self.disposition.addLayout(self.grille)
        self.boutons = {}
        self._boutons(boutons)
        if self.champ:
            self.champ.setFocus()

        self.delai, self.defaut = delai, defaut
        if delai:
            self._libelle_defaut = next((b[0] for b in boutons if b[1] == defaut), None)
            self.compte = QTimer(self)
            self.compte.timeout.connect(self._decompter)
            self.compte.start(1000)
            self._afficher_delai()

    def _boutons(self, boutons):
        """(Re)construit la grille de boutons."""
        while self.grille.count():
            self.grille.takeAt(0).widget().deleteLater()
        self.boutons = {}
        for i, (libelle, valeur, *reste) in enumerate(boutons):
            coul = reste[0] if reste else (SAPIN if i == 0 else ROUGE)
            b = bouton(libelle, lambda v=valeur: self.choisir(v), coul)
            self.grille.addWidget(b, i // self.par_ligne, i % self.par_ligne)
            self.boutons[valeur] = b

    def _afficher_delai(self):
        b = self.boutons.get(self.defaut)
        if b and self._libelle_defaut:
            b.setText(f"{self._libelle_defaut} ({self.delai})")

    def _decompter(self):
        self.delai -= 1
        if self.delai <= 0:
            self.compte.stop()
            self.choisir(self.defaut)
        else:
            self._afficher_delai()

    def choisir(self, valeur):
        self.valeur = valeur
        self.accept()

    def keyPressEvent(self, evenement):
        if evenement.key() == Qt.Key_Escape:
            self.reject()
        elif self.champ is None and evenement.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.accept()

    def attendre(self):
        self.exec()
        self.timer.stop()
        return self.valeur


class _BoiteQuestion(_Boite):
    """Une question ; un clic sur « Voir la réponse » affiche la réponse et la validation,
    dans la même fenêtre."""

    def __init__(self, parent, titre, enonce, reponse, image="lutin"):
        self.enonce, self.reponse = enonce, reponse
        super().__init__(parent, titre, enonce, image, [("Voir la réponse", "voir")],
                         contenu_max=f"{enonce}\n\nRéponse : {reponse}")
        self.verdict = [("Réponse correcte", True, SAPIN), ("Réponse fausse", False, ROUGE)]

    def choisir(self, valeur):
        if valeur == "voir":
            self.texte.setText(f"{self.enonce}\n\nRéponse : {self.reponse}")
            self._boutons(self.verdict)
        else:
            super().choisir(valeur)

    def keyPressEvent(self, evenement):
        if evenement.key() in (Qt.Key_Return, Qt.Key_Enter):
            return              # pas de validation par Entrée : on évite un faux clic
        super().keyPressEvent(evenement)

    def attendre(self):
        while True:             # Échap ne ferme pas : il faut une décision
            self.exec()
            if self.valeur in (True, False):
                break
        self.timer.stop()
        return self.valeur


class Message:
    """Une annonce avec un seul bouton."""

    @staticmethod
    def afficher(parent, titre, texte, image="renne", couleur=ROUGE, fete=0):
        _Boite(parent, titre, texte, image, [("Continuer", True)],
               couleur=couleur, fete=fete).attendre()


class Dialogue:
    """Une fenêtre qui attend une réponse du joueur."""

    @staticmethod
    def saisie(parent, titre, texte, image="bonhomme", parchemin=False):
        """Renvoie le texte tapé, ou None si le joueur annule."""
        f = _Boite(parent, titre, texte, image, [("Valider", True), ("Annuler", None)],
                   saisie=True, parchemin=parchemin)
        return f.champ.text() if f.attendre() else None

    @staticmethod
    def choix(parent, titre, texte, options, image="lapin"):
        """options = [(libellé, valeur[, couleur]), ...]. Renvoie la valeur choisie."""
        return _Boite(parent, titre, texte, image, options).attendre()

    @staticmethod
    def oui_non(parent, titre, texte, image="cadeau", delai=0):
        """Oui / Non. Avec `delai` (secondes), « Non » est choisi automatiquement à la fin."""
        return bool(_Boite(parent, titre, texte, image, [("Oui !", True), ("Non", False)],
                           delai=delai, defaut=False).attendre())

    @staticmethod
    def question(parent, titre, enonce, reponse, image="lutin"):
        """Question puis réponse dans la même fenêtre. True si le joueur a bien répondu."""
        return _BoiteQuestion(parent, titre, enonce, reponse, image).attendre()

    @staticmethod
    def joueur(parent, titre, texte, joueurs, tous, image="lapin", annuler="Annuler"):
        """Un bouton par joueur, à sa couleur. Renvoie le joueur ou None."""
        options = [(f"{j.nom} ({j.score:g})", j, deco.couleur_joueur(tous.index(j)))
                   for j in joueurs]
        return Dialogue.choix(parent, titre, texte, options + [(annuler, None)], image)

    @staticmethod
    def lettre(parent, titre, texte, voyelle_autorisee, image="lapin"):
        """Affiche l'alphabet cliquable. Désactive les voyelles si nécessaire."""
        return _ClavierLettres(parent, titre, texte, voyelle_autorisee, image).attendre()

    @staticmethod
    def mise(parent, titre, texte, score_max, image="cadeau", retour=False, depart=0):
        """Retourne la mise choisie (0..score_max), RETOUR (si `retour` et que le joueur revient
        en arrière), ou None si annulé."""
        return _BoiteMise(parent, titre, texte, score_max, image, retour, depart).attendre()


RETOUR = "retour"


class Accueil(FenetreNoel):
    """La liste du Père Noël : inscription des joueurs."""

    def __init__(self, parent=None):
        super().__init__(parent, "La liste du Père Noël", "traineau", 720)
        self.noms = []
        self.liste = etiquette("Qui joue ce soir ?", TAILLE_LISTE_JOUEURS)
        self.champ = champ(TAILLE_SAISIE_PRENOM)
        self.champ.setMaxLength(14)
        self.champ.setPlaceholderText("Ton prénom…")
        self.champ.returnPressed.connect(self.ajouter)
        self.disposition.addWidget(self.liste, 1)
        ligne = QHBoxLayout()
        ligne.addWidget(self.champ, 1)
        ligne.addWidget(bouton("Ajouter", self.ajouter, SAPIN))
        ligne.addWidget(bouton("Commencer", self.accept))
        self.disposition.addLayout(ligne)
        self.champ.setFocus()

    def ajouter(self):
        nom = self.champ.text().strip()
        if nom and nom.casefold() not in (n.casefold() for n in self.noms) and len(self.noms) < 10:
            self.noms.append(nom)
            self.liste.setText("\n".join("   •   ".join(self.noms[i:i + 2])
                                         for i in range(0, len(self.noms), 2)))
        self.champ.clear()

    def keyPressEvent(self, evenement):
        if evenement.key() == Qt.Key_Escape:
            self.reject()


def demander_joueurs():
    """Renvoie la liste des prénoms, ou None si la fenêtre est fermée."""
    accueil = Accueil()
    valide = accueil.exec()
    accueil.timer.stop()
    if not valide:
        return None
    accueil.ajouter()
    return accueil.noms or ["Joueur 1", "Joueur 2"]

VOYELLES = set("AEIOUY")
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class _ClavierLettres(FenetreNoel):
    """Fenêtre de choix de lettre par clic sur l'alphabet."""

    def __init__(self, parent, titre, texte, voyelle_autorisee, image="lapin"):
        lignes_clavier = 5
        hauteur_bouton = 58
        hauteur = self.BANDEAU + 230 + lignes_clavier * (hauteur_bouton + 8)
        super().__init__(parent, titre, image, hauteur)
        self.lettre = None

        self.disposition.addWidget(etiquette(texte, TAILLE_TEXTE_LETTRE))

        grille = QGridLayout()
        grille.setSpacing(8)
        colonnes = 6
        for i, ch in enumerate(ALPHABET):
            b = bouton(ch, lambda c=ch: self._choisir(c),
                       SAPIN if ch in VOYELLES else ROUGE)
            b.setMinimumSize(88, hauteur_bouton)
            b.setStyleSheet(
                style_bouton(SAPIN if ch in VOYELLES else ROUGE, TAILLE_LETTRE)
                .replace("padding:8px 18px;", "padding:6px 4px;")
            )
            if not voyelle_autorisee and ch in VOYELLES:
                b.setEnabled(False)
                b.setToolTip("Voyelles interdites sur cette case.")
            grille.addWidget(b, i // colonnes, i % colonnes)
        self.disposition.addLayout(grille)

        self.disposition.addWidget(bouton("Annuler", self.reject, "#475569"))

    def _choisir(self, ch):
        self.lettre = ch.lower()
        self.accept()

    def keyPressEvent(self, evenement):
        if evenement.key() == Qt.Key_Escape:
            self.reject()

    def attendre(self):
        self.exec()
        self.timer.stop()
        return self.lettre

class _BoiteMise(FenetreNoel):
    """Sélection de mise avec boutons d'ajustement rapide."""

    DELTAS = (-10, -50, 10, 20, 50, 100)

    def __init__(self, parent, titre, texte, score_max, image="cadeau", retour=False, depart=0):
        hauteur = self.BANDEAU + 420
        super().__init__(parent, titre, image, hauteur)
        self.score_max = max(0, int(score_max))
        self.mise = max(0, min(int(depart), self.score_max))
        self.valide = False
        self.revenir = False
        self._boutons_delta = {}

        self.disposition.addWidget(etiquette(texte, TAILLE_TEXTE_MISE))
        self.affichage_mise = etiquette(f"Mise actuelle : {self.mise} points", TAILLE_MISE_ACTUELLE, SAPIN)
        self.disposition.addWidget(self.affichage_mise)

        grille = QGridLayout()
        grille.setHorizontalSpacing(8)
        for i, delta in enumerate(self.DELTAS):
            libelle = f"+{delta}" if delta > 0 else str(delta)
            couleur = SAPIN if delta > 0 else ROUGE
            b = bouton(libelle, lambda d=delta: self._ajuster(d), couleur)
            b.setMinimumHeight(44)
            grille.addWidget(b, i // 3, i % 3)
            self._boutons_delta[delta] = b
        self.disposition.addLayout(grille)

        actions = QHBoxLayout()
        actions.addWidget(bouton("Valider", self._valider, SAPIN))
        if retour:
            actions.addWidget(bouton("← Retour", self._retour, "#B45309"))
        actions.addWidget(bouton("Annuler", self.reject, "#475569"))
        self.disposition.addLayout(actions)
        self._rafraichir()

    def _ajuster(self, delta):
        nouvelle = max(0, min(self.score_max, self.mise + delta))
        if nouvelle != self.mise:
            self.mise = nouvelle
            self._rafraichir()

    def _rafraichir(self):
        self.affichage_mise.setText(f"Mise actuelle : {self.mise} points")
        for delta, b in self._boutons_delta.items():
            if delta > 0:
                b.setEnabled(self.mise + delta <= self.score_max)
            else:
                b.setEnabled(self.mise + delta >= 0)

    def _valider(self):
        self.valide = True
        self.accept()

    def _retour(self):
        self.revenir = True
        self.accept()

    def keyPressEvent(self, evenement):
        if evenement.key() == Qt.Key_Escape:
            self.reject()
        elif evenement.key() in (Qt.Key_Return, Qt.Key_Enter):
            self._valider()

    def attendre(self):
        self.exec()
        self.timer.stop()
        if self.revenir:
            return RETOUR
        return self.mise if self.valide else None