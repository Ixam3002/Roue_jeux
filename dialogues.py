"""Fenêtres de Noël en Qt : accueil, annonces (Message) et réponses (Dialogue)."""

import random

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFontMetrics, QGuiApplication, QPainter
from PySide6.QtWidgets import (QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout)

import dessins
import parchemin as deco
from outils_qt import entier, lisser, pixmap, police, texte as ecrire

ROUGE, SAPIN, OR, NEIGE = "#B3122E", "#146B3A", "#F2C14E", "#F7FBFF"
CREME, ENCRE = "#FFF4DC", "#3A2310"
CONFETTIS = ["#FF4D4D", "#FFD23F", "#2FB8C6", "#4CC96B", "#B46BE0"]

# illustration : (fonction de dessins.py, largeur de base, largeur affichée)
IMAGES = {
    "renne": ("renne", 215, 180), "troupeau": ("renne", 215, 140),
    "pingouin": ("pingouin", 130, 100), "bonhomme": ("bonhomme", 150, 100),
    "lapin": ("lapin", 110, 100), "lutin": ("lutin", 170, 160),
    "cadeau": ("cadeau", 170, 160), "traineau": ("traineau", 470, 330),
}


def style_bouton(couleur):
    return (f"QPushButton {{background:{couleur}; color:{deco.encre_sur(couleur)};"
            f"border:2px solid {OR}; border-radius:18px; padding:8px 18px;"
            "font-family:Georgia; font-size:16px; font-weight:bold;}"
            f"QPushButton:hover {{background:{deco.teinte(couleur, '#FFFFFF', .2)};}}"
            "QPushButton:disabled {background:#8D99AB; color:#FFFFFF;}")


def bouton(libelle, action, couleur=ROUGE):
    b = QPushButton(libelle)
    b.setStyleSheet(style_bouton(couleur))
    b.setCursor(Qt.PointingHandCursor)
    b.setAutoDefault(False)
    b.clicked.connect(lambda _=False: action())
    return b


def champ(taille=20):
    c = QLineEdit()
    c.setAlignment(Qt.AlignCenter)
    c.setStyleSheet(f"background:{CREME}; color:{ENCRE}; border:2px solid {OR};"
                    f"border-radius:12px; padding:6px; font-family:Georgia; font-size:{taille}px;")
    return c


def etiquette(contenu, taille=16, couleur=ENCRE):
    e = QLabel(contenu)
    e.setWordWrap(True)
    e.setAlignment(Qt.AlignCenter)
    e.setStyleSheet(f"color:{couleur}; background:transparent; font-family:Georgia;"
                    f"font-size:{taille}px; font-weight:bold;")
    return e


class FenetreNoel(QDialog):
    """Boîte de dialogue : paysage, illustration animée et parchemin."""

    LARGEUR, BANDEAU = 640, 190

    def __init__(self, parent, titre, image, hauteur, couleur=ROUGE, fete=0):
        super().__init__(parent)
        self.setWindowTitle(titre)
        self.titre, self.image, self.couleur, self.fete = titre, image, couleur, fete
        ecran = QGuiApplication.primaryScreen()
        if ecran:                       # petit écran : on limite la hauteur
            hauteur = min(hauteur, int(ecran.availableGeometry().height() * 0.92))
        self.hauteur = hauteur
        self.setFixedSize(self.LARGEUR, hauteur)

        corps = self.LARGEUR - 90
        haut = self.BANDEAU + 30
        self.fond = pixmap(deco.fond(self.LARGEUR, hauteur, 1))
        self.rouleau = pixmap(deco.rouleau(corps, hauteur - haut - 30, 1, deco.STYLE))
        self.pos_rouleau = (45 - deco.MARGE, haut - deco.MARGE)

        self.sprites = []
        fonction, base, largeur = IMAGES[image]
        self.sprites = [pixmap(dessins.image(fonction, i, largeur / base)) for i in range(12)]

        self.pas = 0
        self.flocons = [[random.uniform(15, 625), random.uniform(30, hauteur * .7),
                         random.choice([2, 3, 4])] for _ in range(30)]
        self.confettis = [[random.uniform(10, 630), random.uniform(-300, 0),
                           random.uniform(-1.5, 1.5), random.uniform(5, 10),
                           random.choice(CONFETTIS)] for _ in range(45 * fete)]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animer)
        self.timer.start(40)

        self.disposition = QVBoxLayout(self)
        self.disposition.setContentsMargins(75, haut + 62, 75, 52)
        self.disposition.setSpacing(12)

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

        positions = (-150, 0, 150) if self.image == "troupeau" else (0,)
        for n, dx in enumerate(positions):
            s = self.sprites[(self.pas // 2 + n * 4) % 12]
            p.drawPixmap(int(320 + dx - s.width() / 2), int(self.BANDEAU + 4 - s.height()), s)

        ecrire(p, 80, self.BANDEAU + 44, 480, 40, self.titre, 25, self.couleur)
        p.setPen(Qt.NoPen)
        for x, y, _dx, _dy, couleur in self.confettis:
            p.setBrush(QColor(couleur))
            p.drawRect(QRectF(x, y, 6, 8))
        p.end()


def _hauteur_texte(contenu, taille):
    zone = QFontMetrics(police(taille)).boundingRect(
        0, 0, 480, 2000, entier(Qt.TextWordWrap) | entier(Qt.AlignCenter), contenu)
    return zone.height()


class _Boite(FenetreNoel):

    def __init__(self, parent, titre, contenu, image, boutons, saisie=False,
                 couleur=ROUGE, fete=0, parchemin=False):
        taille = 22 if parchemin else 18
        par_ligne = 2 if any(len(b[0]) > 12 for b in boutons) else 3
        lignes = (len(boutons) + par_ligne - 1) // par_ligne
        hauteur = (self.BANDEAU + 170 + _hauteur_texte(contenu, taille)
                   + (60 if saisie else 0) + lignes * 52)
        super().__init__(parent, titre, image, hauteur, couleur, fete)
        self.valeur = None

        self.disposition.addWidget(etiquette(contenu, taille), 1)
        self.champ = None
        if saisie:
            self.champ = champ()
            self.champ.returnPressed.connect(lambda: self.choisir(boutons[0][1]))
            self.disposition.addWidget(self.champ)

        grille = QGridLayout()
        for i, (libelle, valeur, *reste) in enumerate(boutons):
            coul = reste[0] if reste else (SAPIN if i == 0 else ROUGE)
            b = bouton(libelle, lambda v=valeur: self.choisir(v), coul)
            grille.addWidget(b, i // par_ligne, i % par_ligne)
        self.disposition.addLayout(grille)
        if self.champ:
            self.champ.setFocus()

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
    def oui_non(parent, titre, texte, image="cadeau"):
        return bool(Dialogue.choix(parent, titre, texte, [("Oui !", True), ("Non", False)], image))

    @staticmethod
    def joueur(parent, titre, texte, joueurs, tous, image="lapin", annuler="Annuler"):
        """Un bouton par joueur, à sa couleur. Renvoie le joueur ou None."""
        options = [(f"{j.nom} ({j.score:g})", j, deco.couleur_joueur(tous.index(j)))
                   for j in joueurs]
        return Dialogue.choix(parent, titre, texte, options + [(annuler, None)], image)


class Accueil(FenetreNoel):
    """La liste du Père Noël : inscription des joueurs."""

    def __init__(self, parent=None):
        super().__init__(parent, "La liste du Père Noël", "traineau", 720)
        self.noms = []
        self.liste = etiquette("Qui joue ce soir ?", 19)
        self.champ = champ(18)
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
            self.liste.setText("\n".join(self.noms))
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
