"""Volumes 3D fabriqués en Python pour le QML (`import Noel3D`) : tour de potier, tube et bloc arrondi.

Tous les personnages et décors sont composés de ces trois formes et des primitives de Qt Quick 3D.
"""

from __future__ import annotations

import math
from array import array
from functools import lru_cache

from PySide6.QtCore import Property, QByteArray, Signal
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DGeometry

QML_IMPORT_NAME = "Noel3D"
QML_IMPORT_MAJOR_VERSION = 1

COTES = 28              # facettes autour d'un axe


def _norme(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _croix(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def _maillage(grille):
    """Grille [[(position, normale)]] → (sommets, indices), faces tournées vers leur normale."""
    sommets, indices = array("f"), array("I")
    colonnes = len(grille[0])
    for ligne in grille:
        for position, normale in ligne:
            sommets.extend((*position, *normale))
    for i in range(len(grille) - 1):
        for k in range(colonnes - 1):
            coins = (grille[i][k], grille[i+1][k], grille[i+1][k+1], grille[i][k+1])
            numeros = (i*colonnes + k, (i+1)*colonnes + k, (i+1)*colonnes + k+1, i*colonnes + k+1)
            for a, b, c in ((0, 1, 2), (0, 2, 3)):
                pa, pb, pc = coins[a][0], coins[b][0], coins[c][0]
                face = _croix([pb[n]-pa[n] for n in range(3)], [pc[n]-pa[n] for n in range(3)])
                if sum(f * f for f in face) < 1e-12:
                    continue
                normale = [sum(coins[x][1][n] for x in (a, b, c)) for n in range(3)]
                endroit = sum(f * n for f, n in zip(face, normale)) >= 0
                indices.extend((numeros[a], numeros[b], numeros[c]) if endroit
                               else (numeros[a], numeros[c], numeros[b]))
    return sommets.tobytes(), indices.tobytes()


def _bornes(sommets):
    valeurs = array("f", sommets)
    axes = [valeurs[n::6] for n in range(3)]
    return [min(a) for a in axes], [max(a) for a in axes]


def _lisser(points, pas=5):
    """Courbe de Catmull-Rom passant par tous les points."""
    if len(points) < 3:
        return points
    etendus = [points[0], *points, points[-1]]
    courbe = []
    for i in range(1, len(etendus) - 2):
        p0, p1, p2, p3 = etendus[i-1:i+3]
        for k in range(pas):
            t = k / pas
            courbe.append(tuple(
                0.5 * (2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3)
                for a, b, c, d in zip(p0, p1, p2, p3)))
    return [*courbe, points[-1]]


@lru_cache(maxsize=None)
def revolution(profil: tuple, lisse: bool):
    """Profil (rayon, hauteur) de bas en haut, tourné autour de l'axe vertical."""
    points = [(max(0.0, r), y) for r, y in (_lisser(list(profil)) if lisse else profil)]
    grille = []
    segments = [points] if lisse else [points[i:i+2] for i in range(len(points) - 1)]
    for segment in segments:                # arêtes vives : chaque segment a ses propres normales
        lignes = []
        for i, (r, y) in enumerate(segment):
            (r0, y0), (r1, y1) = segment[max(0, i-1)], segment[min(len(segment)-1, i+1)]
            nr, ny = _norme((y1 - y0, r0 - r1))
            lignes.append([((r*math.cos(a), y, r*math.sin(a)), (nr*math.cos(a), ny, nr*math.sin(a)))
                           for a in (math.tau * k / COTES for k in range(COTES + 1))])
        grille.append(lignes)
    sommets, indices, decalage = b"", array("I"), 0
    for lignes in grille:
        s, i = _maillage(lignes)
        sommets += s
        indices.extend(n + decalage for n in array("I", i))
        decalage += len(s) // 24
    return sommets, indices.tobytes()


@lru_cache(maxsize=None)
def tube(points: tuple, debut: float, fin: float):
    """Tube aux bouts arrondis le long d'une courbe, de rayon `debut` à `fin`."""
    axe = _lisser([tuple(p) for p in points], 6)
    n = len(axe)
    tangentes = [_norme([axe[min(n-1, i+1)][k] - axe[max(0, i-1)][k] for k in range(3)]) for i in range(n)]
    repere = (0.0, 0.0, 1.0) if abs(tangentes[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    anneaux = []                            # (centre, rayon, tangente, inclinaison de la normale)
    for k in range(6):
        a = math.pi / 2 * k / 6
        centre = [axe[0][c] - tangentes[0][c] * debut * math.cos(a) for c in range(3)]
        anneaux.append((centre, debut * math.sin(a), tangentes[0], -math.cos(a)))
    for i, centre in enumerate(axe):
        anneaux.append((centre, debut + (fin - debut) * i / (n - 1), tangentes[i], 0.0))
    for k in range(5, -1, -1):
        a = math.pi / 2 * k / 6
        centre = [axe[-1][c] + tangentes[-1][c] * fin * math.cos(a) for c in range(3)]
        anneaux.append((centre, fin * math.sin(a), tangentes[-1], math.cos(a)))
    grille = []
    for centre, rayon, t, inclinaison in anneaux:
        u = _norme(_croix(t, repere))
        v = _croix(t, u)
        repere = _croix(u, t)               # transport du repère : le tube ne vrille pas
        plat = math.sqrt(max(0.0, 1 - inclinaison * inclinaison))
        ligne = []
        for k in range(17):
            a = math.tau * k / 16
            d = [u[c] * math.cos(a) + v[c] * math.sin(a) for c in range(3)]
            ligne.append((tuple(centre[c] + d[c] * rayon for c in range(3)),
                          _norme([d[c] * plat + t[c] * inclinaison for c in range(3)])))
        grille.append(ligne)
    return _maillage(grille)


@lru_cache(maxsize=None)
def bloc(largeur: float, hauteur: float, profondeur: float, rayon: float):
    """Pavé aux arêtes arrondies, centré."""
    rayon = min(rayon, largeur / 2, hauteur / 2, profondeur / 2)
    demi = (largeur / 2 - rayon, hauteur / 2 - rayon, profondeur / 2 - rayon)
    n = 6

    def angles(depart, combien):            # chaque quart de tour est subdivisé, bords doublés
        return [(depart + q * math.pi/2 + math.pi/2 * k/n, q) for q in range(combien) for k in range(n + 1)]
    grille = []
    for lat, q in angles(-math.pi/2, 2):
        ligne = []
        for lon, p in [*angles(0, 4), (0.0, 0)]:
            d = (math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon))
            signes = (1 if p in (0, 3) else -1, 1 if q else -1, 1 if p in (0, 1) else -1)
            ligne.append((tuple(s * m + rayon * c for s, m, c in zip(signes, demi, d)), d))
        grille.append(ligne)
    bas = [((0.0, -hauteur/2, 0.0), (0.0, -1.0, 0.0))] * len(grille[0])
    haut = [((0.0, hauteur/2, 0.0), (0.0, 1.0, 0.0))] * len(grille[0])
    return _maillage([bas, *grille, haut])


class _Volume(QQuick3DGeometry):
    """Base : reconstruit le maillage quand une propriété change."""

    change = Signal()

    def _construire(self):
        raise NotImplementedError

    def maj(self):
        maillage = self._construire()
        self.clear()
        if maillage:
            sommets, indices = maillage
            bas, haut = _bornes(sommets)
            self.setVertexData(QByteArray(sommets))
            self.setIndexData(QByteArray(indices))
            self.setStride(24)
            self.setBounds(QVector3D(*bas), QVector3D(*haut))
            self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
            attribut = QQuick3DGeometry.Attribute
            self.addAttribute(attribut.PositionSemantic, 0, attribut.F32Type)
            self.addAttribute(attribut.NormalSemantic, 12, attribut.F32Type)
            self.addAttribute(attribut.IndexSemantic, 0, attribut.U32Type)
        self.update()
        self.change.emit()


def _reglage(type_qml, nom, conversion):
    def lire(self):
        return getattr(self, nom)

    def ecrire(self, valeur):
        valeur = conversion(valeur)
        if valeur != getattr(self, nom):
            setattr(self, nom, valeur)
            self.maj()
    return Property(type_qml, lire, ecrire, notify=_Volume.change)


def _paquets(taille):
    def convertir(liste):
        plate = [float(v) for v in liste]
        return tuple(tuple(plate[i:i+taille]) for i in range(0, len(plate) - taille + 1, taille))
    return convertir


@QmlElement
class Revolution(_Volume):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._profil, self._lisse = (), True

    def _construire(self):
        return revolution(self._profil, self._lisse) if len(self._profil) > 1 else None
    profil = _reglage("QVariantList", "_profil", _paquets(2))
    lisse = _reglage(bool, "_lisse", bool)


@QmlElement
class Tube(_Volume):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._points, self._debut, self._fin = (), 5.0, 5.0

    def _construire(self):
        return tube(self._points, self._debut, self._fin) if len(self._points) > 1 else None
    points = _reglage("QVariantList", "_points", _paquets(3))
    debut = _reglage(float, "_debut", float)
    fin = _reglage(float, "_fin", float)


@QmlElement
class Bloc(_Volume):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._l, self._h, self._p, self._r = 100.0, 100.0, 100.0, 10.0

    def _construire(self):
        return bloc(self._l, self._h, self._p, self._r)
    largeur = _reglage(float, "_l", float)
    hauteur = _reglage(float, "_h", float)
    profondeur = _reglage(float, "_p", float)
    rayon = _reglage(float, "_r", float)
