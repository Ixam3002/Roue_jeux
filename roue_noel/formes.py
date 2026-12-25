"""Dessin (QPainter) des formes du memory, dans une case de 66 x 66."""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QPainterPath, QPolygonF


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
