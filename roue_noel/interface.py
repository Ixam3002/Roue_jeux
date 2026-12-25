"""Fenêtre principale Qt : décor de Noël, roue, devinette et scores."""

import math
import random

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from roue_noel import decor_roue, dessins
from roue_noel import parchemin as deco
from roue_noel.lecture_sons import FenetreVolume, sons
from roue_noel.outils_qt import lisser, pixmap, texte
from roue_noel.roue import Roue

# Tout est placé sur une « scène » de 1600 x 900, agrandie à la taille de la fenêtre.
L, H = 1600, 900
CENTRE_ROUE, RAYON = (300, 445), 325
SCORES = (650, 170, 420, 580)
DEVINETTE = (1135, 170, 480, 580)       # x, y, largeur, hauteur
BOUTON = QRectF(1260, 665, 300, 52)
BOUTON_SON = QRectF(1510, 28, 56, 56)

ROUGE, SAPIN, OR, NEIGE, ENCRE = "#B3122E", "#146B3A", "#F2C14E", "#F7FBFF", "#3A2310"
RESOLUTION = 1.25                       # finesse des images dessinées

# Délais (en secondes) entre deux passages, distincts pour le sol et le ciel
DELAIS_ANIM = {
    "sol": (20, 120),
    "ciel": (30, 180),               # traîneau beaucoup plus rare
    "etoile_filante": (5.0, 45.0),
}

# nom : (dessin, largeur de base, largeur affichée)
SPRITES = {
    "renne": ("renne", 215, 125), "petit_renne": ("renne", 215, 88),
    "pingouin": ("pingouin", 130, 64), "bebe_pingouin": ("pingouin", 130, 42),
    "lapin": ("lapin", 110, 54), "traineau": ("traineau", 470, 270),
    "bonhomme": ("bonhomme", 150, 82),
}
# Qui passe ensemble : [(image, distance derrière le premier)], pixels par seconde
PASSAGES = {
    "renne": ([("renne", 0)], 80),
    "troupeau": ([("renne", 0), ("petit_renne", 118), ("renne", 215)], 80),
    "famille": ([("pingouin", 0), ("bebe_pingouin", 58), ("bebe_pingouin", 102)], 45),
    "lapins": ([("lapin", 0), ("lapin", 70)], 66),
    "traineau": ([("traineau", 0)], 100),
}


# Dégradé de l'élan : vert -> jaune -> orange -> rouge
ETAPES_JAUGE = ((0.0, "#2E9D3A"), (0.35, "#F2C14E"), (0.7, "#F57C00"), (1.0, "#C1121F"))


def couleur_jauge(progression):
    """Couleur de la barre d'élan, en dégradé continu selon la progression (0 à 1)."""
    progression = max(0.0, min(progression, 1.0))
    for (p0, c0), (p1, c1) in zip(ETAPES_JAUGE, ETAPES_JAUGE[1:]):
        if progression <= p1:
            t = (progression - p0) / (p1 - p0)
            a, b = QColor(c0), QColor(c1)
            return QColor(round(a.red() + (b.red() - a.red()) * t),
                          round(a.green() + (b.green() - a.green()) * t),
                          round(a.blue() + (b.blue() - a.blue()) * t))
    return QColor(ETAPES_JAUGE[-1][1])


class _Horloge:
    """Fournit à la roue la méthode after() dont elle a besoin."""

    def __init__(self, parent):
        self.parent = parent

    def after(self, delai, fonction):
        QTimer.singleShot(delai, fonction)


class Interface(QWidget):

    def __init__(self, cases_texte, gestion_joueurs, callback_manche, callback_reponse, enigme):
        super().__init__()
        self.gestion_joueurs = gestion_joueurs
        self.callback_manche = callback_manche
        self.callback_reponse = callback_reponse
        self.gestion_actions = None
        self.occupe = False             # vrai pendant qu'un tour est en cours
        self._roue_armee = False

        self.setWindowTitle("La roue de Noël")
        self.setMinimumSize(800, 480)
        self.resize(1400, 800)
        self.setMouseTracking(True)

        self.statut = ""
        self.progres = 0.0
        self.temps = 0.0
        self.phase = 0
        self.fond = None
        self.lumieres = []

        self.couronnes = [self._reduire(decor_roue.couronne(i)) for i in range(4)]
        self.rouleaux = [pixmap(deco.rouleau(l, h, RESOLUTION, deco.STYLE))
                         for _, _, l, h in (DEVINETTE, SCORES)]
        self.images = {}
        self.passants = []              # [groupe, position x]
        self.attente = {
            "sol": random.uniform(*DELAIS_ANIM["sol"]),
            "ciel": random.uniform(*DELAIS_ANIM["ciel"]),
        }
        self.ordre_sol = []

        # État de l'étoile filante (dans le ciel de la scène 1600x900)
        self.etoile_active = False
        self.etoile_pas = 0
        self.etoile_max_pas = 30
        self.etoile_depart = (0.0, 0.0)
        self.attente_etoile = random.uniform(*DELAIS_ANIM["etoile_filante"])

        self.flocons = [[random.uniform(0, 1), random.uniform(0, 1),
                         random.choice([2, 3, 3, 4, 5]), random.uniform(0, 6.3)]
                        for _ in range(110)]

        self.reinitialiser_pour_manche(cases_texte, enigme)

        self.recomposer = QTimer(self)  # redessine le paysage après un redimensionnement
        self.recomposer.setSingleShot(True)
        self.recomposer.timeout.connect(self._composer_fond)

        self.anim = QTimer(self)
        self.anim.timeout.connect(self._animer)
        self.anim.start(16)

    # ---------- préparation ----------

    def _reduire(self, image):
        cote = round(2 * RAYON * RESOLUTION)
        return pixmap(image.resize((cote, cote), decor_roue.Image.LANCZOS))

    def reinitialiser_pour_manche(self, cases, enigme):
        sons.arreter_effet("chargement")
        sons.arreter_effet("tourner_roue")
        self.cases_texte = cases
        self.disque = self._reduire(decor_roue.disque(cases))
        self.enigme = enigme
        self.tout_reveler = False
        self.roue = Roue(
            root=_Horloge(self), nombre_cases=len(cases), dessiner_roue=self.update,
            actualiser_jauge=self.actualiser_jauge, afficher_statut=self.afficher_statut,
            fin_rotation=self._fin_rotation_roue)
        self._roue_armee = False
        self.update()

    def changer_cases(self, cases):
        """Redessine la roue avec de nouvelles cases (même nombre), sans toucher à la manche."""
        if list(cases) == list(self.cases_texte):
            return
        self.cases_texte = list(cases)
        self.disque = self._reduire(decor_roue.disque(self.cases_texte))
        self.update()

    def _fin_rotation_roue(self, index_case):
        sons.arreter_effet("tourner_roue")
        self._roue_armee = False
        self.callback_manche(index_case)

    def lier_gestion_actions(self, gestion_actions):
        self.gestion_actions = gestion_actions
        self.update()

    def reveler_lettre(self, lettre):
        trouvees = self.enigme.proposer(lettre)
        consonnes_trouvees = self.enigme.toutes_consonnes_trouvees()
        self.update()
        if trouvees:
            sons.jouer_effet("bravo")
        return trouvees, consonnes_trouvees

    def reveler_phrase(self):
        """Dévoile toutes les lettres (réponse trouvée)."""
        self.tout_reveler = True
        self.update()

    def actualiser_jauge(self, progression):
        self.progres = max(0.0, min(progression, 1.0))
        self.update()

    def afficher_statut(self, message):
        self.statut = message
        self.update()

    def actualiser_scores(self):
        self.update()

    def _composer_fond(self):
        ratio = self.devicePixelRatioF()
        w, h = round(self.width() * ratio), round(self.height() * ratio)
        e = min(w / L, h / H)
        zones = [(0, int(w * .30)), (int(w * .42), int(w * .80))]
        image, lumieres = dessins.paysage(w, h, e, zones)
        self.fond = pixmap(image)
        self.lumieres = [(x / ratio, y / ratio) for x, y in lumieres]
        self.update()

    def resizeEvent(self, _):
        self.recomposer.start(120)

    def _sprite(self, cle, numero):
        if (cle, numero) not in self.images:
            nom, base, largeur = SPRITES[cle]
            self.images[cle, numero] = pixmap(
                dessins.image(nom, numero, largeur * RESOLUTION / base))
        return self.images[cle, numero]

    # ---------- animation ----------

    def _animer_etoile_filante(self, dt):
        if self.etoile_active:
            self.etoile_pas += 1
            if self.etoile_pas >= self.etoile_max_pas:
                self.etoile_active = False
                self.etoile_pas = 0
                self.attente_etoile = random.uniform(*DELAIS_ANIM["etoile_filante"])
            return

        self.attente_etoile -= dt
        if self.attente_etoile <= 0:
            self.etoile_active = True
            self.etoile_pas = 0
            self.etoile_depart = (
                random.uniform(0.0, L * 0.7),
                random.uniform(50.0, 160.0),
            )
            sons.jouer_effet("etoile_filante", facteur_reduction_son = 0.2)

    def _animer(self):
        dt = 0.016
        self.temps += dt
        self.phase = int(self.temps * 2) % 4

        self._animer_etoile_filante(dt)

        for passage in list(self.passants):
            groupe = passage[0]
            passage[1] += PASSAGES[groupe][1] * dt
            if passage[1] > L + 500:
                self.passants.remove(passage)
                voie = "ciel" if groupe == "traineau" else "sol"
                self.attente[voie] = random.uniform(*DELAIS_ANIM[voie])

        for voie in ("sol", "ciel"):
            occupee = any((p[0] == "traineau") == (voie == "ciel") for p in self.passants)
            if occupee:
                continue
            self.attente[voie] -= dt
            if self.attente[voie] <= 0:
                if voie == "ciel":
                    self.passants.append(["traineau", -250])
                    sons.jouer_effet("traineau_qui_passe", delai_ms=1800)
                    QTimer.singleShot(7800, lambda: sons.jouer_effet("pere_noel"))
                else:
                    if not self.ordre_sol:
                        self.ordre_sol = ["renne", "famille", "lapins", "troupeau"]
                        random.shuffle(self.ordre_sol)
                    groupe = self.ordre_sol.pop()
                    self.passants.append([groupe, -150])
                    if groupe in ("renne", "troupeau"):
                        sons.jouer_effet("grelot_rennes", delai_ms=1200)
                        QTimer.singleShot(9000, lambda: sons.jouer_effet("grelot_rennes"))
                        QTimer.singleShot(18000, lambda: sons.jouer_effet("grelot_rennes"))
        self.update()

    # ---------- dessin ----------

    def _transformation(self):
        """Échelle et marges pour centrer la scène dans la fenêtre."""
        s = min(self.width() / L, self.height() / H)
        return s, (self.width() - L * s) / 2, self.height() - H * s

    def _image(self, p, image, x, y):
        l, h = image.width() / RESOLUTION, image.height() / RESOLUTION
        p.drawPixmap(QRectF(x, y, l, h), image, QRectF(image.rect()))

    def paintEvent(self, _):
        p = QPainter(self)
        lisser(p)
        if self.fond is None:
            self._composer_fond()
        p.drawPixmap(self.rect(), self.fond)

        p.setPen(Qt.NoPen)
        for i, (x, y) in enumerate(self.lumieres):
            p.setBrush(QColor(decor_roue.AMPOULES[(i + self.phase) % 4]))
            p.drawEllipse(QPointF(x, y), 2.6, 2.6)
        p.setBrush(QColor(NEIGE))
        for x, y, t, decalage in self.flocons:
            yy = (y * self.height() + self.temps * t * 9) % self.height()
            xx = x * self.width() + math.sin(self.temps + decalage) * 8
            p.drawEllipse(QRectF(xx, yy, t, t))

        s, dx, dy = self._transformation()
        p.translate(dx, dy)
        p.scale(s, s)

        self._dessiner_etoile_filante(p)
        self._dessiner_roue(p)
        self._dessiner_titre(p)
        self._dessiner_personnages(p)
        self._dessiner_devinette(p)
        self._dessiner_scores(p)
        self._dessiner_bouton_son(p)
        p.end()

    def _dessiner_etoile_filante(self, p):
        if not self.etoile_active:
            return
        prog = self.etoile_pas / self.etoile_max_pas
        x0, y0 = self.etoile_depart
        x = x0 + self.etoile_pas * 13.0
        y = y0 + self.etoile_pas * 4.0

        # Traînée + tête lumineuse (proche de ta logique d'origine, adaptée à QPainter)
        p.save()
        alpha = int(255 * math.sin(prog * math.pi))
        pen_trainee = QPen(QColor(191, 208, 255, alpha), 3.0)
        pen_trainee.setCapStyle(Qt.RoundCap)
        p.setPen(pen_trainee)
        p.drawLine(QPointF(x - 55, y - 17), QPointF(x, y))

        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 246, 200, alpha))
        p.drawEllipse(QPointF(x, y), 4.2, 4.2)

        # Optionnel : si tu veux superposer le rendu PIL de dessins.etoile_filante
        # sprite = pixmap(dessins.etoile_filante(prog, RESOLUTION))
        # self._image(p, sprite, x - 12, y - 12)
        p.restore()

    def _dessiner_bouton_son(self, p):
        p.save()
        p.setPen(QPen(QColor(OR), 3))
        p.setBrush(QColor(SAPIN if sons.actif else "#64748B"))
        p.drawEllipse(BOUTON_SON)

        # Petit engrenage stylisé au centre
        cx, cy = BOUTON_SON.center().x(), BOUTON_SON.center().y()
        p.translate(cx, cy)
        p.setPen(QPen(QColor(NEIGE), 3))
        p.setBrush(Qt.NoBrush)
        for i in range(6):
            angle = i * math.pi / 3
            p.drawLine(
                QPointF(math.cos(angle) * 11, math.sin(angle) * 11),
                QPointF(math.cos(angle) * 18, math.sin(angle) * 18),
            )
        p.drawEllipse(QPointF(0, 0), 12, 12)
        p.setBrush(QColor(SAPIN if sons.actif else "#64748B"))
        p.drawEllipse(QPointF(0, 0), 5, 5)
        p.restore()

    def _dessiner_roue(self, p):
        x, y = CENTRE_ROUE
        cadre = QRectF(-RAYON, -RAYON, 2 * RAYON, 2 * RAYON)
        p.save()
        p.translate(x, y)
        p.save()
        p.rotate(-self.roue.angle_actuel)      # même sens que le calcul de la case
        p.drawPixmap(cadre, self.disque, QRectF(self.disque.rect()))
        p.restore()
        couronne = self.couronnes[self.phase]
        p.drawPixmap(cadre, couronne, QRectF(couronne.rect()))
        p.restore()

    def _dessiner_titre(self, p):
        for decalage, couleur in ((3, ROUGE), (0, NEIGE)):
            texte(p, decalage, 30 + decalage, L, 70, "La roue de Noël", 54, couleur)

    def _dessiner_personnages(self, p):
        bonhomme = self._sprite("bonhomme", int(self.temps * 9) % 12)
        self._image(p, bonhomme, 705, H - 10 - bonhomme.height() / RESOLUTION)
        for groupe, x in self.passants:
            for n, (cle, retard) in enumerate(PASSAGES[groupe][0]):
                image = self._sprite(cle, (int(self.temps * 16) + n * 4) % 12)
                l, h = image.width() / RESOLUTION, image.height() / RESOLUTION
                if groupe == "traineau":
                    y = 100 + math.sin(self.temps * 1.8) * 14 - h / 2
                else:
                    y = H - h - 4
                self._image(p, image, x - retard - l / 2, y)

    def _parchemin(self, p, numero, x, y):
        self._image(p, self.rouleaux[numero], x - deco.MARGE, y - deco.MARGE)

    def _dessiner_devinette(self, p):
        x, y, l, h = DEVINETTE
        self._parchemin(p, 0, x, y)
        texte(p, x, y + 24, l, 36, "L'énigme", 35, deco.ROUGE_FONCE)
        texte(p, x + 20, y + 68, l - 40, 56, "Thème : " + self.enigme.theme, 30, SAPIN)
        self._dessiner_lettres(p, x + 22, y + 140, l - 44, 250)

        texte(p, x + 20, y + 400, l - 40, 26, "Lettres déjà proposées", 25, deco.ROUGE_FONCE)
        proposees = "  ".join(self.enigme.proposees) or "Aucune"
        texte(p, x + 25, y + 428, l - 50, 58, proposees, 22, ENCRE)

        p.setPen(QPen(QColor(OR), 3))
        p.setBrush(QColor("#8D99AB" if self.occupe or self.roue.rotation_en_cours else SAPIN))
        p.drawRoundedRect(BOUTON, 26, 26)
        texte(p, BOUTON.x(), BOUTON.y(), BOUTON.width(), BOUTON.height(),
              "Proposer la réponse", 20, NEIGE)

    def _dessiner_lettres(self, p, x, y, largeur, hauteur):
        """Cases de la phrase, sans couper les mots, taille adaptée à la place."""
        mots = self.enigme.phrase.split()
        for case in range(58, 35, -2):
            pas = case + 4
            lignes, ligne, occupe = [], [], 0
            for mot in mots:
                taille = len(mot) * pas
                if ligne and occupe + taille > largeur:
                    lignes.append((ligne, occupe - case // 2))
                    ligne, occupe = [], 0
                ligne.append(mot)
                occupe += taille + case // 2
            lignes.append((ligne, occupe - case // 2))
            if (len(lignes) * (case + 10) <= hauteur
                    and max(len(m) for m in mots) * pas <= largeur):
                break

        yy = y + (hauteur - len(lignes) * (case + 10)) / 2
        for ligne, occupe in lignes:
            xx = x + (largeur - occupe) / 2
            for mot in ligne:
                for c in mot:
                    visible = self.tout_reveler or self.enigme.visible(c)
                    if c.isalnum():
                        p.setPen(QPen(QColor("#8A5A28"), 2))
                        p.setBrush(QColor("#FFFDF5" if visible else SAPIN))
                        p.drawRoundedRect(QRectF(xx, yy, case, case), 5, 5)
                    if visible:
                        texte(p, xx, yy, case, case, c.upper(), case * .8, ENCRE)
                    xx += pas
                xx += case // 2
            yy += case + 10

    def _dessiner_scores(self, p):
        x, y, l, h = SCORES
        self._parchemin(p, 1, x, y)
        joueurs = self.gestion_joueurs.joueurs
        index = self.gestion_joueurs.index_actuel

        couleur = deco.couleur_joueur(index)
        p.setPen(QPen(QColor(OR), 2))
        p.setBrush(QColor(couleur))
        p.drawRoundedRect(QRectF(x + 22, y + 30, l - 44, 68), 8, 8)
        encre = deco.encre_sur(couleur)
        texte(p, x + 22, y + 34, l - 44, 24, "Au tour de", 26, encre)
        texte(p, x + 28, y + 58, l - 56, 36, self.gestion_joueurs.actuel.nom, 35, encre)
        texte(p, x, y + 108, l, 28, "La hotte des scores", 24, deco.ROUGE_FONCE)

        pas = min(46, 300 / max(1, len(joueurs)))
        for i, joueur in enumerate(joueurs):
            yy = y + 142 + i * pas
            fond = deco.couleur_joueur(i)
            encre_ligne = ENCRE
            if i == index:
                p.setPen(QPen(QColor(OR), 2))
                p.setBrush(QColor(fond))
                p.drawRoundedRect(QRectF(x + 16, yy, l - 32, pas - 2), 6, 6)
                encre_ligne = deco.encre_sur(fond)
            p.setPen(QPen(QColor(OR), 2))
            p.setBrush(QColor(fond))
            p.drawEllipse(QPointF(x + 30, yy + pas / 2), 6, 6)
            mise = self.gestion_actions.mises.get(joueur, 0) if self.gestion_actions else 0
            texte(p, x + 42, yy, 130, pas, joueur.nom, 24, encre_ligne,
                  Qt.AlignLeft | Qt.AlignVCenter)
            if mise:
                texte(p, x + 160, yy, 62, pas, f"mise {mise:g}", 16, encre_ligne)
            texte(p, x + 210, yy, l - 232, pas, f"{joueur.score:g} pts", 22, encre_ligne,
                  Qt.AlignRight | Qt.AlignVCenter)

        texte(p, x, y + 448, l, 24, "Élan du lancer", 35, deco.ROUGE_FONCE)
        p.setPen(QPen(QColor(OR), 2))
        p.setBrush(QColor("#FFF4DC"))
        p.drawRoundedRect(QRectF(x + 28, y + 476, l - 56, 20), 10, 10)
        if self.progres:
            p.setPen(Qt.NoPen)
            p.setBrush(couleur_jauge(self.progres))
            p.drawRoundedRect(QRectF(x + 31, y + 479, (l - 62) * self.progres, 14), 7, 7)
        texte(p, x + 20, y + 504, l - 40, 60, self.statut, 30, SAPIN)

    # ---------- souris ----------

    def _point(self, evenement):
        s, dx, dy = self._transformation()
        pos = evenement.position()
        return QPointF((pos.x() - dx) / s, (pos.y() - dy) / s)

    def _sur_la_roue(self, point):
        return math.hypot(point.x() - CENTRE_ROUE[0], point.y() - CENTRE_ROUE[1]) <= RAYON

    def mouseMoveEvent(self, evenement):
        point = self._point(evenement)
        actif = self._sur_la_roue(point) or BOUTON.contains(point) or BOUTON_SON.contains(point)
        self.setCursor(Qt.PointingHandCursor if actif else Qt.ArrowCursor)

    def mousePressEvent(self, evenement):
        if evenement.button() != Qt.LeftButton or self.occupe or self.roue.rotation_en_cours:
            return
        point = self._point(evenement)
        if BOUTON_SON.contains(point):
            FenetreVolume(sons, self).exec()
            self.update()
            return
        if self.occupe or self.roue.rotation_en_cours:
            return
        if self._sur_la_roue(point):
            self._roue_armee = True
            self.roue.commencer()
            sons.jouer_effet("chargement", facteur_reduction_son=50)       # tant que le bouton reste appuyé
        elif BOUTON.contains(point):
            self.callback_reponse()

    def mouseReleaseEvent(self, evenement):
        if evenement.button() == Qt.LeftButton:
            sons.arreter_effet("chargement")
            self.roue.arreter()
            if self._roue_armee:
                self._roue_armee = False
                if not self.occupe and self.roue.rotation_en_cours:
                    sons.jouer_effet("tourner_roue")