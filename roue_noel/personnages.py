"""Dessin (QPainter) des personnages de Noël du mini-jeu « Souviens-toi ».

Chaque personnage se dessine dans une case de 200 x 300 ; les vêtements (bonnet, écharpe,
manteau) et la posture varient d'un tirage à l'autre. Le personnage occupe le bas de la case.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

from roue_noel.souviens_toi import COULEURS, Personnage

LARGEUR, HAUTEUR = 200, 350            # 50 px de marge en haut : bonnets et sauts
PEAU, NEIGE, ENCRE = "#F2C9A0", "#FFFFFF", "#2B2B2B"
TETE = QPointF(100, 88)             # centre de la tête
EPAULES = ((66, 148), (134, 148))   # gauche, droite
BRAS = 62                           # longueur d'un bras


def _poly(*points) -> QPolygonF:
    return QPolygonF([QPointF(x, y) for x, y in points])


def _foncer(couleur: str, facteur: int = 130) -> QColor:
    return QColor(couleur).darker(facteur)


def _remplir(p: QPainter, couleur: str, contour: str | None = ENCRE, epaisseur: float = 2.5) -> None:
    p.setBrush(QColor(couleur))
    p.setPen(QPen(QColor(contour), epaisseur) if contour else Qt.NoPen)


# ---------- corps selon l'espèce ----------

def _corps(p: QPainter, espece: str) -> None:
    """Jambes, tronc et tête nus ; les vêtements viennent ensuite."""
    _remplir(p, "#000000", None)
    p.setBrush(QColor(0, 0, 0, 40))
    p.drawEllipse(QRectF(40, 268, 120, 22))               # ombre au sol

    if espece == "bonhomme_neige":
        _remplir(p, NEIGE)
        p.drawEllipse(QRectF(38, 128, 124, 128))
        p.drawEllipse(TETE, 40, 40)
        return

    pieds = {"pingouin": "#F28C1E", "renne": "#6B4423", "pain_epice": "#B5651D",
             "casse_noisette": "#222222"}.get(espece, "#5A3A22")
    _remplir(p, pieds)
    p.drawRoundedRect(QRectF(62, 244, 32, 30), 10, 10)
    p.drawRoundedRect(QRectF(106, 244, 32, 30), 10, 10)
    if espece == "lutin":                                   # chaussons pointus
        p.drawPolygon(_poly((60, 262), (36, 256), (62, 274)))
        p.drawPolygon(_poly((140, 262), (164, 256), (138, 274)))

    tronc = {"pingouin": "#222222", "pain_epice": "#B5651D", "renne": "#8B5A2B",
             "casse_noisette": "#FFFFFF"}.get(espece, "#7A5230")
    _remplir(p, tronc)
    p.drawRoundedRect(QRectF(58, 130, 84, 124), 22, 22)
    if espece == "pingouin":
        _remplir(p, NEIGE, None)
        p.drawEllipse(QRectF(72, 150, 56, 96))

    tete = {"pingouin": "#222222", "pain_epice": "#B5651D", "renne": "#8B5A2B"}.get(espece, PEAU)
    _remplir(p, tete)
    if espece == "casse_noisette":
        p.drawRoundedRect(QRectF(62, 52, 76, 70), 10, 10)
    else:
        p.drawEllipse(TETE, 40, 40)


def _traits(p: QPainter, espece: str) -> None:
    """Visage et accessoires propres à chaque espèce (après le corps, avant les vêtements)."""
    x, y = TETE.x(), TETE.y()
    yeux = QColor(ENCRE)
    if espece == "renne":
        _remplir(p, "#6B4423")
        for sens in (-1, 1):                                # bois
            pen = QPen(QColor("#6B4423"), 7, Qt.SolidLine, Qt.RoundCap)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawLine(QPointF(x + sens * 24, y - 32), QPointF(x + sens * 38, y - 66))
            p.drawLine(QPointF(x + sens * 33, y - 52), QPointF(x + sens * 52, y - 58))
            p.drawLine(QPointF(x + sens * 31, y - 46), QPointF(x + sens * 22, y - 70))
    if espece == "lutin":
        _remplir(p, PEAU)
        p.drawPolygon(_poly((x - 38, y - 4), (x - 66, y - 22), (x - 36, y - 26)))
        p.drawPolygon(_poly((x + 38, y - 4), (x + 66, y - 22), (x + 36, y - 26)))
    if espece == "casse_noisette":
        _remplir(p, "#F5F5F5")
        p.drawRoundedRect(QRectF(x - 24, y + 14, 48, 12), 5, 5)       # moustache
        _remplir(p, "#444444")
        p.drawRect(QRectF(x - 22, y + 30, 44, 18))                    # mâchoire
        p.setPen(QPen(QColor("#FFFFFF"), 2))
        for i in range(1, 5):
            p.drawLine(QPointF(x - 22 + i * 9, y + 30), QPointF(x - 22 + i * 9, y + 48))

    # yeux
    p.setPen(Qt.NoPen)
    p.setBrush(yeux if espece != "pingouin" else QColor(NEIGE))
    for sens in (-1, 1):
        p.drawEllipse(QPointF(x + sens * 15, y - 8), 4.5, 5.5)

    if espece in ("lutin", "pere_noel", "pain_epice"):
        p.setBrush(QColor(255, 120, 120, 150))
        for sens in (-1, 1):
            p.drawEllipse(QPointF(x + sens * 26, y + 8), 7, 5)
    if espece in ("lutin", "pain_epice", "pere_noel"):
        bouche = "#FFFFFF" if espece == "pain_epice" else "#8B2E2E"
        p.setPen(QPen(QColor(bouche), 3, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(x - 14, y + 4, 28, 20), 200 * 16, 140 * 16)
    if espece == "pere_noel":
        _remplir(p, NEIGE, "#BBBBBB", 1.5)
        chemin = QPainterPath(QPointF(x - 40, y + 4))
        chemin.cubicTo(x - 46, y + 52, x + 46, y + 52, x + 40, y + 4)
        chemin.cubicTo(x + 20, y + 22, x - 20, y + 22, x - 40, y + 4)
        p.drawPath(chemin)
        p.drawEllipse(QPointF(x - 12, y + 6), 14, 8)
        p.drawEllipse(QPointF(x + 12, y + 6), 14, 8)
        _remplir(p, "#F2A58E", None)
        p.drawEllipse(QPointF(x, y - 2), 7, 6)
    if espece == "renne":
        _remplir(p, "#E5282B", None)
        p.drawEllipse(QPointF(x, y + 12), 10, 9)
        _remplir(p, "#6B4423", None)
        p.drawEllipse(QPointF(x - 42, y - 18), 11, 16)
        p.drawEllipse(QPointF(x + 42, y - 18), 11, 16)
    if espece == "bonhomme_neige":
        _remplir(p, "#F28C1E")
        p.drawPolygon(_poly((x, y - 2), (x + 34, y + 6), (x, y + 12)))
        p.setBrush(QColor(ENCRE))
        for dy in (0, 28, 56):
            p.drawEllipse(QPointF(100, 160 + dy), 5, 5)
    if espece == "pingouin":
        _remplir(p, "#F28C1E")
        p.drawPolygon(_poly((x - 12, y + 6), (x + 12, y + 6), (x, y + 24)))
        _remplir(p, NEIGE, None)
        p.drawEllipse(QPointF(x - 15, y - 8), 9, 11)
        p.drawEllipse(QPointF(x + 15, y - 8), 9, 11)
        p.setBrush(QColor(ENCRE))
        p.drawEllipse(QPointF(x - 14, y - 7), 4, 5)
        p.drawEllipse(QPointF(x + 14, y - 7), 4, 5)
    if espece == "pain_epice":
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#FFFFFF"))
        for dy in (0, 26):
            p.drawEllipse(QPointF(100, 168 + dy), 5, 5)
        p.drawRoundedRect(QRectF(60, 224, 80, 6), 3, 3)


# ---------- vêtements ----------

def _manteau(p: QPainter, couleur: str) -> None:
    _remplir(p, couleur)
    p.drawRoundedRect(QRectF(56, 138, 88, 100), 18, 18)
    p.setPen(QPen(_foncer(couleur, 160), 2))
    p.drawLine(QPointF(100, 140), QPointF(100, 236))
    p.setPen(Qt.NoPen)
    p.setBrush(_foncer(couleur, 170))
    for dy in (160, 186, 212):
        p.drawEllipse(QPointF(100, dy), 4.5, 4.5)
    _remplir(p, NEIGE, "#BBBBBB", 1.5)                      # bas du manteau
    p.drawRoundedRect(QRectF(54, 228, 92, 12), 6, 6)


def _echarpe(p: QPainter, couleur: str) -> None:
    _remplir(p, couleur)
    p.drawRoundedRect(QRectF(60, 124, 80, 20), 10, 10)
    p.drawRoundedRect(QRectF(108, 132, 22, 62), 6, 6)       # bout qui pend
    p.setPen(QPen(_foncer(couleur, 150), 3))
    for dy in (160, 174):
        p.drawLine(QPointF(108, dy), QPointF(130, dy))


def _bonnet(p: QPainter, couleur: str, espece: str) -> None:
    x, y = TETE.x(), TETE.y()
    haut = y - 30 if espece != "casse_noisette" else y - 36
    _remplir(p, couleur)
    chemin = QPainterPath(QPointF(x - 42, haut + 4))
    chemin.cubicTo(x - 40, haut - 40, x + 10, haut - 56, x + 54, haut - 30)
    chemin.cubicTo(x + 44, haut - 24, x + 42, haut - 10, x + 42, haut + 4)
    chemin.closeSubpath()
    p.drawPath(chemin)
    _remplir(p, NEIGE, "#BBBBBB", 1.5)
    p.drawRoundedRect(QRectF(x - 46, haut - 4, 92, 18), 9, 9)           # bordure
    p.drawEllipse(QPointF(x + 56, haut - 28), 12, 12)                     # pompon


VETEMENTS_DESSIN = (("manteau", _manteau), ("écharpe", _echarpe))


# ---------- bras selon la posture ----------

def _bras(p: QPainter, posture: str, couleur_manche: str) -> None:
    """Chaque bras = un trait épais (la manche) terminé par une main."""
    (gx, gy), (dx, dy) = EPAULES
    if posture == "bras_leves":
        fins = ((gx - 30, gy - BRAS + 4), (dx + 30, dy - BRAS + 4))
    elif posture == "coucou":
        fins = ((gx - 14, gy + BRAS - 6), (dx + 36, dy - BRAS + 12))
    elif posture == "saute":
        fins = ((gx - 36, gy - 24), (dx + 36, dy - 24))
    else:                                       # bras baissés (et penché)
        fins = ((gx - 16, gy + BRAS - 4), (dx + 16, dy + BRAS - 4))
    for (sx, sy), (fx, fy) in zip(EPAULES, fins):
        p.setPen(QPen(QColor(ENCRE), 17, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(sx, sy), QPointF(fx, fy))
        p.setPen(QPen(QColor(couleur_manche), 12, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(sx, sy), QPointF(fx, fy))
        _remplir(p, PEAU)
        p.drawEllipse(QPointF(fx, fy), 9, 9)


def dessiner_personnage(p: QPainter, perso: Personnage, x: float, y: float, echelle: float) -> None:
    """Dessine le personnage avec son coin haut-gauche en (x, y), agrandi de `echelle`."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    p.translate(x, y)
    p.scale(echelle, echelle)
    p.translate(0, HAUTEUR - 300)          # le dessin lui-même fait 300 de haut
    if perso.posture == "penche":
        p.translate(100, 280)
        p.rotate(-13)
        p.translate(-100, -280)
    if perso.posture == "saute":
        p.translate(0, -26)

    _corps(p, perso.espece)
    _traits(p, perso.espece)
    _bras(p, perso.posture, COULEURS[perso.manteau])
    for nom, dessin in VETEMENTS_DESSIN:
        dessin(p, COULEURS[perso.couleur(nom)])
    _bonnet(p, COULEURS[perso.bonnet], perso.espece)
    p.restore()
