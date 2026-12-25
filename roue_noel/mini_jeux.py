"""Mini-jeux : quiz musique en fenêtre ; memory, souviens-toi et image floue en plein écran."""

import math
import threading

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from roue_noel import images_mystere, memory_logique, souviens_toi
from roue_noel import parchemin as deco
from roue_noel.dialogues import (
    ROUGE,
    SAPIN,
    Dialogue,
    FenetreNoel,
    bouton,
    etiquette,
    style_bouton,
)
from roue_noel.lecture_sons import sons
from roue_noel.outils_qt import lisser, pixmap, texte
from roue_noel.personnages import HAUTEUR as H_PERSO
from roue_noel.personnages import LARGEUR as L_PERSO
from roue_noel.personnages import dessiner_personnage

# ---------- Tailles des polices (à modifier ici) ----------
# Le titre des petites fenêtres et les boutons normaux se règlent dans dialogues.py.

# Titres (plein écran)
TAILLE_TITRE_PLEIN_ECRAN = 34     # nom du jeu et pot
TAILLE_TITRE_MEMORY = 48          # « Mémorisez la série de ... »

# Informations
TAILLE_INFO = 32                  # participation, pot, état de Spotify, réponse
TAILLE_CONSIGNE = 32              # consignes du quiz musique
TAILLE_QUESTION_GAGNANT = 32      # « Qui a gagné ? » en plein écran
TAILLE_NOMS_SERIE = 30            # solution du memory écrite en toutes lettres

# Comptes à rebours
TAILLE_CHRONO_MUSIQUE = 150
TAILLE_CHRONO_MEMORY = 110
TAILLE_CHRONO_PRETS = 64
TAILLE_CHRONO_IMAGE = 64          # affiche aussi la réponse de l'image

# Contenu des jeux
TAILLE_NOMBRE_MEMORY = 30         # chiffre dessiné dans une case (case de 66)
PART_MESSAGE_PRETS = 0.2          # « Prêts ? » : part de la hauteur disponible

# Boutons
TAILLE_GROS_BOUTON = 30           # boutons des jeux en plein écran
# ----------------------------------------------------------

def _polygone(*points):
    return QPolygonF([QPointF(x, y) for x, y in points])


def _reguliere(cotes, rayon=23, creux=None, depart=-90):
    points = []
    for i in range(cotes):
        a = math.radians(depart + i * 360 / cotes)
        r = creux if creux and i % 2 else rayon
        points.append((33 + r*math.cos(a), 33 + r*math.sin(a)))
    return _polygone(*points)


def dessiner_forme(p, forme):
    """Dessine la forme au centre d'une case de 66 x 66."""
    if forme == "Carré":
        p.drawRect(QRectF(12, 12, 42, 42))
    elif forme == "Rectangle":
        p.drawRect(QRectF(8, 20, 50, 26))
    elif forme == "Rond":
        p.drawEllipse(QRectF(11, 11, 44, 44))
    elif forme == "Ovale":
        p.drawEllipse(QRectF(8, 18, 50, 30))
    elif forme == "Triangle":
        p.drawPolygon(_reguliere(3, 25))
    elif forme == "Losange":
        p.drawPolygon(_polygone((33, 7), (52, 33), (33, 59), (14, 33)))
    elif forme == "Pentagone":
        p.drawPolygon(_reguliere(5))
    elif forme == "Hexagone":
        p.drawPolygon(_reguliere(6, depart=0))
    elif forme == "Octogone":
        p.drawPolygon(_reguliere(8, depart=-67.5))
    elif forme == "Étoile":
        p.drawPolygon(_reguliere(10, 26, 11))
    elif forme == "Croix":
        p.drawPolygon(_polygone((25, 9), (41, 9), (41, 25), (57, 25), (57, 41), (41, 41),
                                (41, 57), (25, 57), (25, 41), (9, 41), (9, 25), (25, 25)))
    elif forme == "Flèche":
        p.drawPolygon(_polygone((8, 25), (34, 25), (34, 13), (59, 33), (34, 53),
                                (34, 41), (8, 41)))
    elif forme == "Trapèze":
        p.drawPolygon(_polygone((21, 17), (45, 17), (58, 49), (8, 49)))
    elif forme == "Éclair":
        p.drawPolygon(_polygone((37, 6), (17, 37), (31, 37), (25, 60), (50, 27),
                                (35, 27), (45, 6)))
    elif forme == "Sapin":
        p.drawPolygon(_polygone((33, 6), (47, 22), (40, 22), (52, 37), (45, 37), (57, 51),
                                (37, 51), (37, 60), (29, 60), (29, 51), (9, 51), (21, 37),
                                (14, 37), (26, 22), (19, 22)))
    elif forme == "Demi-cercle":
        p.drawPie(QRectF(8, 19, 50, 50), 0, 180 * 16)
    elif forme == "Anneau":
        chemin = QPainterPath()                     # remplissage pair-impair : trou au centre
        chemin.addEllipse(QRectF(9, 9, 48, 48))
        chemin.addEllipse(QRectF(21, 21, 24, 24))
        p.drawPath(chemin)
    elif forme == "Cœur":
        chemin = QPainterPath(QPointF(33, 56))
        chemin.cubicTo(2, 36, 8, 11, 22, 11)
        chemin.cubicTo(28, 11, 32, 15, 33, 21)
        chemin.cubicTo(34, 15, 38, 11, 44, 11)
        chemin.cubicTo(58, 11, 64, 36, 33, 56)
        p.drawPath(chemin)
    elif forme == "Lune":
        chemin = QPainterPath(QPointF(42, 9))
        chemin.cubicTo(8, 2, 0, 56, 42, 57)
        chemin.cubicTo(21, 46, 21, 20, 42, 9)
        p.drawPath(chemin)
    elif forme == "Goutte":
        chemin = QPainterPath(QPointF(33, 7))
        chemin.cubicTo(40, 21, 50, 30, 50, 42)
        chemin.cubicTo(50, 65, 16, 65, 16, 42)
        chemin.cubicTo(16, 30, 26, 21, 33, 7)
        p.drawPath(chemin)
    elif forme == "Nuage":
        chemin = QPainterPath()
        chemin.setFillRule(Qt.WindingFill)
        chemin.addEllipse(QRectF(8, 28, 24, 22))
        chemin.addEllipse(QRectF(18, 15, 30, 30))
        chemin.addEllipse(QRectF(36, 27, 23, 23))
        chemin.addRect(QRectF(20, 36, 28, 14))
        p.drawPath(chemin.simplified())
    elif forme == "Cloche":
        chemin = QPainterPath(QPointF(10, 49))
        chemin.cubicTo(20, 42, 14, 12, 33, 12)
        chemin.cubicTo(52, 12, 46, 42, 56, 49)
        chemin.closeSubpath()
        p.drawPath(chemin)
        p.drawEllipse(QRectF(27, 49, 12, 10))
        p.drawEllipse(QRectF(28, 5, 10, 9))


class Element(QWidget):
    """Une case du memory : une forme (noire ou colorée) avec son numéro."""

    def __init__(self, element, cote, numero):
        super().__init__()
        self.element, self.cote, self.numero = element, cote, numero
        self.surligne = False
        self.setFixedSize(cote, int(cote * 1.3))

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        p.save()
        p.scale(self.cote / 66, self.cote / 66)     # dessin prévu en 66 x 66, agrandi
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#E53935" if self.surligne else "#C9952E"), 5 if self.surligne else 2))
        p.drawRoundedRect(QRectF(1, 1, 64, 64), 8, 8)
        p.setPen(QPen(QColor("#334155"), 2))
        p.setBrush(QColor(memory_logique.code_couleur(self.element)))
        dessiner_forme(p, self.element.forme)
        p.restore()
        texte(p, 0, self.cote + 4, self.cote, self.height() - self.cote - 4, str(self.numero),
              self.cote * .3, "#F2C14E" if not self.surligne else "#FF8A80")
        p.end()


class SelectionParticipants(FenetreNoel):
    """Un seul écran : on coche les joueurs qui participent au mini-jeu."""

    def __init__(self, parent, type_jeu, joueurs):
        lignes = (len(joueurs) + 2) // 3
        super().__init__(parent, f"Mini-jeu : {type_jeu}", "cadeau", 470 + lignes * 56)
        self.joueurs = joueurs
        self.participants = []
        self.disposition.addWidget(etiquette(
            "Tout le monde participe : décochez ceux qui ne jouent pas.\n"
            "La participation coûte 50 points.", TAILLE_INFO))

        grille = QGridLayout()
        for i, joueur in enumerate(joueurs):
            b = bouton(joueur.nom, lambda: None, deco.couleur_joueur(i))
            b.clicked.connect(lambda _=False, j=joueur, w=b: self._cocher(j, w))
            if joueur.score < 50:               # pas assez de points
                b.setEnabled(False)
                b.setToolTip("Il faut au moins 50 points.")
            else:                               # tout le monde participe, sauf avis contraire
                self.participants.append(joueur)
                b.setText(f"✔ {joueur.nom}")
            grille.addWidget(b, i // 3, i % 3)
        self.disposition.addLayout(grille)
        self.disposition.addStretch()

        actions = QHBoxLayout()
        self.lancer = bouton("Lancer le jeu", self.accept, SAPIN)
        self.lancer.setEnabled(False)
        actions.addWidget(self.lancer)
        actions.addWidget(bouton("Annuler", self.reject))
        self.disposition.addLayout(actions)
        self.lancer.setEnabled(bool(self.participants))

    def _cocher(self, joueur, b):
        if joueur in self.participants:
            self.participants.remove(joueur)
            b.setText(joueur.nom)
        else:
            self.participants.append(joueur)
            b.setText(f"✔ {joueur.nom}")
        self.lancer.setEnabled(bool(self.participants))

    def reject(self):
        self.participants = []
        super().reject()


class MiniJeu(FenetreNoel):

    def __init__(self, parent, type_jeu, participants, tous, pot, quizz_musique):
        super().__init__(parent, f"Mini-jeu : {type_jeu}", "cadeau", 820)
        self.type_jeu, self.participants, self.tous = type_jeu, participants, tous
        self.quizz_musique = quizz_musique
        self.gagnants = None            # None = mini-jeu abandonné
        self.disposition.addWidget(etiquette(f"Pot à gagner : {pot} points", TAILLE_INFO, ROUGE))

        self.zone = QScrollArea()
        self.zone.setWidgetResizable(True)
        self.zone.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget "
                                "{background: transparent; border: none;}")
        self.disposition.addWidget(self.zone, 1)
        self._nouvelle_page()

        self._musique()

    def _nouvelle_page(self):
        ancienne = self.zone.takeWidget()
        if ancienne:
            ancienne.deleteLater()     # on est peut-être dans un de ses boutons
        page = QWidget()
        self.page = QVBoxLayout(page)
        self.page.setAlignment(Qt.AlignTop)
        self.zone.setWidget(page)

    def _demander_gagnant(self, consigne):
        self.page.addWidget(etiquette(consigne, TAILLE_CONSIGNE))
        grille = QGridLayout()
        for i, joueur in enumerate(self.participants):
            couleur = deco.couleur_joueur(self.tous.index(joueur))
            grille.addWidget(bouton(joueur.nom, lambda j=joueur: self._terminer([j]), couleur),
                             i // 3, i % 3)
        self.page.addLayout(grille)
        self.page.addWidget(bouton("Personne n'a trouvé", lambda: self._terminer([]), "#475569"))

    def _terminer(self, gagnants):
        self.gagnants = gagnants
        self.accept()

    # ---------- quiz musique ----------
    def _musique(self):
        self.page.addWidget(etiquette("Écoutez et devinez le titre et/ou l'artiste.",
                                      TAILLE_CONSIGNE))
        self.info = etiquette("Connexion à Spotify…", TAILLE_INFO, SAPIN)
        self.page.addWidget(self.info)
        self.chrono_texte = etiquette("30", TAILLE_CHRONO_MUSIQUE, ROUGE)     # décompte en très grand
        self.chrono_texte.hide()
        self.page.addWidget(self.chrono_texte)
        self.chrono = QTimer(self)
        self.chrono.timeout.connect(self._decompter_musique)
        self.reveler = bouton("Révéler la réponse", self._reveler)
        self.reveler.setEnabled(False)
        self.page.addWidget(self.reveler)
        self.etat, self.abandon = [], threading.Event()

        def lancer():                   # en arrière-plan : la fenêtre reste fluide
            try:
                sons.arreter_musique()
                self.quizz_musique.choisir_piste_aleatoire()
                if not self.abandon.is_set():
                    self.quizz_musique.lancer_piste()
                if self.abandon.is_set():
                    self.quizz_musique.arreter()
                self.etat.append(None)
            except Exception as erreur:
                self.etat.append(str(erreur))

        threading.Thread(target=lancer, daemon=True).start()
        self.surveillance = QTimer(self)
        self.surveillance.timeout.connect(self._surveiller)
        self.surveillance.start(100)

    def _surveiller(self):
        if not self.etat:
            return
        self.surveillance.stop()
        self.reveler.setEnabled(True)
        if self.etat[0] is not None:
            self.info.setText(f"Spotify indisponible : {self.etat[0]}")
            return
        self.info.setText("Musique en cours…")
        self.restant = 30
        self.chrono_texte.show()
        self.chrono.start(1000)

    def _decompter_musique(self):
        self.restant -= 1
        self.chrono_texte.setText(str(self.restant))
        if self.restant <= 0:
            self.chrono.stop()
            self.quizz_musique.arreter()
            self.info.setText("Temps écoulé !")

    def _reveler(self):
        sons.demarrer_musique()
        self.reveler.setEnabled(False)
        self.chrono.stop()
        self.chrono_texte.hide()
        self.quizz_musique.arreter()
        self.info.setText(f"Réponse : {self.quizz_musique.obtenir_reponse()}")
        self._demander_gagnant("Quel joueur a trouvé le morceau ?")

    # ---------- fermeture ----------
    def reject(self):
        """Croix ou Échap : on demande confirmation avant d'abandonner."""
        if Dialogue.oui_non(self, "Abandonner ?",
                            "Le mini-jeu sera annulé et les mises remboursées.", "pingouin"):
            super().reject()

    def done(self, code):
        self.abandon.set()
        self.surveillance.stop()
        self.chrono.stop()
        self.quizz_musique.arreter()
        self.timer.stop()
        super().done(code)


class _Prets(QWidget):
    """Écran d'attente « Prêts ? » en très grand."""

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        texte(p, 0, 0, self.width(), self.height(), "Prêts ?", self.height() * PART_MESSAGE_PRETS, "#FFFFFF")
        p.end()


class _PleinEcran(QDialog):
    """Base des mini-jeux projetés en plein écran."""

    def __init__(self, parent, titre, participants, tous, pot):
        super().__init__(parent)
        self.setWindowTitle(titre)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        ecran = parent.screen().geometry()      # l'écran où se trouve le jeu
        self.setMinimumSize(ecran.size())       # impose la taille de tout l'écran
        self.setGeometry(ecran)
        self.largeur_ecran, self.hauteur_ecran = ecran.width(), ecran.height()
        self.setStyleSheet("QDialog {background: #0B2545;}")
        self.participants, self.tous = participants, tous
        self.gagnants = None            # None = mini-jeu abandonné
        self.choisis = []
        self.decompte = QTimer(self)

        self.page = QVBoxLayout(self)
        self.page.setContentsMargins(30, 20, 30, 20)
        self.page.addWidget(etiquette(f"{titre}  —  pot : {pot} points",
                                      TAILLE_TITRE_PLEIN_ECRAN, "#F2C14E"))

    def _barre_boutons(self):
        self.consigne = etiquette("", TAILLE_QUESTION_GAGNANT, "#FFFFFF")
        self.consigne.hide()
        self.page.addWidget(self.consigne)
        self.boutons = QHBoxLayout()
        self.page.addLayout(self.boutons)

    def _gros_bouton(self, libelle, action, couleur):
        b = bouton(libelle, action, couleur)
        b.setStyleSheet(style_bouton(couleur, TAILLE_GROS_BOUTON))
        self.boutons.addWidget(b)
        return b

    def _ecran_prets(self, secondes, caches, demarrer):
        """Affiche « Prêts ? » ; le jeu n'apparaît qu'après un clic sur Commencer."""
        for widget in caches:
            widget.hide()
        duree = etiquette(f"{secondes} secondes", TAILLE_CHRONO_PRETS, "#FFFFFF")
        prets = _Prets()
        self.page.insertWidget(1, duree)        # juste sous le titre
        self.page.insertWidget(2, prets, 1)

        def commencer():
            bouton_commencer.hide()
            duree.hide()
            prets.hide()
            for widget in caches:
                widget.show()
            demarrer()

        bouton_commencer = self._gros_bouton("Commencer", commencer, SAPIN)

    def _choix_gagnant(self, question="Qui a gagné ?"):
        self.consigne.setText(f"{question} (plusieurs choix possibles)")
        self.consigne.show()
        grille = QGridLayout()                      # 5 joueurs par ligne
        for i, joueur in enumerate(self.participants):
            couleur = deco.couleur_joueur(self.tous.index(joueur))
            b = self._gros_bouton(joueur.nom, lambda: None, couleur)
            b.clicked.connect(lambda _=False, j=joueur, w=b: self._cocher(j, w))
            grille.addWidget(b, i // 5, i % 5)
        self.page.insertLayout(self.page.indexOf(self.boutons), grille)
        self.valider = self._gros_bouton("Valider", self._terminer, SAPIN)
        self.valider.setEnabled(False)
        self._gros_bouton("Personne n'a trouvé", self._personne, "#475569")

    def _cocher(self, joueur, b):
        if joueur in self.choisis:
            self.choisis.remove(joueur)
            b.setText(joueur.nom)
        else:
            self.choisis.append(joueur)
            b.setText(f"✔ {joueur.nom}")
        self.valider.setEnabled(bool(self.choisis))

    def _terminer(self):
        self.gagnants = list(self.choisis)
        self.accept()

    def _personne(self):
        self.gagnants = []
        self.accept()

    def reject(self):
        """Croix ou Échap : on demande confirmation avant d'abandonner."""
        if Dialogue.oui_non(self, "Abandonner ?",
                            "Le mini-jeu sera annulé et les mises remboursées.", "pingouin"):
            super().reject()

    def done(self, code):
        self.decompte.stop()
        super().done(code)


DUREE_MEMORY = 20           # secondes pour mémoriser la série


class Memory(_PleinEcran):
    """Une série de 10 formes à mémoriser, puis une question sur l'une d'elles."""

    def __init__(self, parent, participants, tous, pot):
        super().__init__(parent, "Memory", participants, tous, pot)
        self.avec_couleurs = True
        self.secondes = DUREE_MEMORY

        self.titre = etiquette("Mémorisez la série de formes", TAILLE_TITRE_MEMORY, "#FFFFFF")
        self.page.addWidget(self.titre)
        self.page.addStretch()

        # les cases prennent presque toute la largeur de l'écran
        self.cote = int(min((self.largeur_ecran - 100) / memory_logique.LONGUEUR - 30,
                            self.hauteur_ecran * .30))
        self.serie = QWidget()
        self.ligne = QHBoxLayout(self.serie)
        self.ligne.setSpacing(30)
        self.page.addWidget(self.serie)

        self.compteur = etiquette(str(self.secondes), TAILLE_CHRONO_MEMORY, "#F2C14E")
        self.page.addWidget(self.compteur)
        self.page.addStretch()
        self._barre_boutons()
        self.bouton_couleurs = self._gros_bouton("", self._basculer_couleurs, "#475569")
        self.resultat = self._gros_bouton("Poser la question", self._question, ROUGE)
        self.resultat.hide()
        self.decompte.timeout.connect(self._decompter)
        self._nouvelle_serie()

        def demarrer():
            self.bouton_couleurs.hide()
            self.decompte.start(1000)

        self._ecran_prets(self.secondes, [self.titre, self.serie, self.compteur], demarrer)

    def _nouvelle_serie(self):
        """Tire la série (et sa question) et recrée les cases."""
        self.sequence = memory_logique.generer_serie(self.avec_couleurs)
        self.la_question = memory_logique.poser_question(self.sequence, self.avec_couleurs)
        self.bouton_couleurs.setText("Couleurs : oui" if self.avec_couleurs else "Couleurs : non")
        while self.ligne.count():
            widget = self.ligne.takeAt(0).widget()
            if widget:
                widget.deleteLater()
        self.cases = [Element(e, self.cote, i + 1) for i, e in enumerate(self.sequence)]
        for case in self.cases:
            self.ligne.addWidget(case)

    def _basculer_couleurs(self):
        self.avec_couleurs = not self.avec_couleurs
        self._nouvelle_serie()

    def _decompter(self):
        self.secondes -= 1
        self.compteur.setText(str(self.secondes))
        if self.secondes <= 0:
            self.decompte.stop()
            place = self.serie.sizePolicy()
            place.setRetainSizeWhenHidden(True)     # rien ne bouge quand on masque
            self.serie.setSizePolicy(place)
            self.serie.hide()
            self.compteur.setText("Série masquée !")
            self.resultat.show()

    def _question(self):
        self.resultat.hide()
        self.compteur.hide()
        self.titre.setText(self.la_question.enonce)
        self.reponse = self._gros_bouton("Voir la réponse", self._reponse, ROUGE)

    def _reponse(self):
        self.reponse.hide()
        self.titre.setText(f"{self.la_question.enonce}\nRéponse : {self.la_question.reponse}")
        self.cases[self.la_question.position - 1].surligne = True
        self.serie.show()
        self._choix_gagnant("Qui a trouvé ?")


DUREE_SOUVIENS_TOI = 10     # secondes pour regarder la scène


class _Scene(QWidget):
    """Les trois personnages, alignés, aussi grands que possible."""

    def __init__(self, scene):
        super().__init__()
        self.scene = scene

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        hauteur_nom = max(50, self.height() * 0.12)          # place du nom sous chaque personnage
        echelle = min((self.height() - hauteur_nom) / H_PERSO,
                      self.width() / (L_PERSO * len(self.scene) + 40))
        total = L_PERSO * echelle * len(self.scene) + 40 * (len(self.scene) - 1)
        x = (self.width() - total) / 2
        y = (self.height() - hauteur_nom - H_PERSO * echelle) / 2
        for perso in self.scene:
            dessiner_personnage(p, perso, x, y, echelle)
            nom = souviens_toi.PERSONNAGES[perso.espece]
            nom = nom[0].upper() + nom[1:]
            if len(nom) > 14:                               # deux lignes, même taille pour tous
                mots = nom.split()
                milieu = len(mots) // 2 + (1 if len(mots) > 3 else 0)
                nom = " ".join(mots[:milieu]) + "\n" + " ".join(mots[milieu:])
            texte(p, x - 20, y + H_PERSO * echelle, L_PERSO * echelle + 40, hauteur_nom,
                  nom, hauteur_nom * 0.36, "#FFFFFF")
            x += L_PERSO * echelle + 40
        p.end()


class SouvienToi(_PleinEcran):
    """Trois personnages de Noël pendant 10 secondes, puis une question sur la scène."""

    def __init__(self, parent, participants, tous, pot):
        super().__init__(parent, "Souviens-toi", participants, tous, pot)
        self.secondes = DUREE_SOUVIENS_TOI
        self.scene = souviens_toi.generer_scene()
        self.la_question = souviens_toi.poser_question(self.scene)

        self.titre = etiquette("Observez bien la scène !", TAILLE_TITRE_MEMORY, "#FFFFFF")
        self.page.addWidget(self.titre)
        self.dessin = _Scene(self.scene)
        place = self.dessin.sizePolicy()
        place.setRetainSizeWhenHidden(True)
        self.dessin.setSizePolicy(place)
        self.page.addWidget(self.dessin, 1)
        self.compteur = etiquette(str(self.secondes), TAILLE_CHRONO_MEMORY, "#F2C14E")
        self.page.addWidget(self.compteur)
        self._barre_boutons()
        self.question = self._gros_bouton("Poser la question", self._poser, ROUGE)
        self.question.hide()
        self.decompte.timeout.connect(self._decompter)
        self._ecran_prets(self.secondes, [self.titre, self.dessin, self.compteur],
                          lambda: self.decompte.start(1000))

    def _decompter(self):
        self.secondes -= 1
        self.compteur.setText(str(self.secondes))
        if self.secondes <= 0:
            self.decompte.stop()
            self.dessin.hide()
            self.compteur.setText("Scène masquée !")
            self.question.show()

    def _poser(self):
        self.question.hide()
        self.compteur.hide()
        self.titre.setText(self.la_question.enonce)
        self.reponse = self._gros_bouton("Voir la réponse", self._reponse, ROUGE)

    def _reponse(self):
        self.reponse.hide()
        self.titre.setText(f"{self.la_question.enonce}\nRéponse : {self.la_question.reponse}")
        self.dessin.show()
        self._choix_gagnant("Qui a trouvé ?")


class _Cadre(QWidget):
    """Affiche l'image aussi grande que possible, sans la déformer."""

    def __init__(self):
        super().__init__()
        self.image = None

    def afficher(self, image):
        self.image = pixmap(image)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        e = min(self.width() / self.image.width(), self.height() / self.image.height())
        l, h = self.image.width() * e, self.image.height() * e
        p.drawPixmap(QRectF((self.width() - l) / 2, (self.height() - h) / 2, l, h),
                     self.image, QRectF(self.image.rect()))
        p.end()


class ImageFloue(_PleinEcran):
    """Une image très floue qui se précise pendant 30 secondes."""

    PAS = 250       # millisecondes entre deux images

    def __init__(self, parent, participants, tous, pot, fichier):
        super().__init__(parent, "Image floue", participants, tous, pot)
        self.reponse_texte = images_mystere.nom_reponse(fichier)
        self.nette = images_mystere.preparer(
            fichier, self.largeur_ecran - 100, int(self.hauteur_ecran * .65))
        self.ecoule = 0

        self.compteur = etiquette(f"{images_mystere.DUREE} s", TAILLE_CHRONO_IMAGE, "#F2C14E")
        self.page.addWidget(self.compteur)
        self.cadre = _Cadre()
        self.cadre.afficher(images_mystere.flouter(self.nette, 0))
        self.page.addWidget(self.cadre, 1)
        self._barre_boutons()
        self.devoiler = self._gros_bouton("Dévoiler l'image", self._devoiler, ROUGE)
        self.devoiler.hide()
        self.decompte.timeout.connect(self._decompter)
        self._ecran_prets(images_mystere.DUREE, [self.compteur, self.cadre],
                          lambda: self.decompte.start(self.PAS))

    def _decompter(self):
        self.ecoule += self.PAS
        duree = images_mystere.DUREE * 1000
        self.cadre.afficher(images_mystere.flouter(self.nette, self.ecoule / duree))
        self.compteur.setText(f"{math.ceil((duree - self.ecoule) / 1000)} s")
        if self.ecoule >= duree:
            self.decompte.stop()
            self.compteur.setText("Temps écoulé !")
            self.devoiler.show()

    def _devoiler(self):
        self.devoiler.hide()
        self.cadre.afficher(self.nette)
        self.compteur.setText(f"Réponse : {self.reponse_texte}")
        self._choix_gagnant("Qui a trouvé ?")