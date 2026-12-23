"""Petits outils communs à toutes les fenêtres Qt."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPixmap


def pixmap(image):
    """Convertit une image PIL (nos dessins) en image Qt."""
    image = image.convert("RGBA")
    donnees = image.tobytes("raw", "RGBA")
    q = QImage(donnees, image.width, image.height, 4 * image.width, QImage.Format_RGBA8888)
    return QPixmap.fromImage(q.copy())


def entier(drapeau):
    """Valeur numérique d'un drapeau Qt, quelle que soit la version de PySide6."""
    return int(getattr(drapeau, "value", drapeau))


def police(taille, gras=True, famille="Georgia"):
    f = QFont(famille)
    f.setPixelSize(max(1, round(taille)))
    f.setBold(gras)
    return f


def texte(p, x, y, l, h, contenu, taille, couleur, alignement=Qt.AlignCenter, gras=True):
    """Écrit dans un rectangle ; réduit la police si le texte ne rentre pas."""
    zone = QRectF(x, y, l, h)
    drapeaux = entier(alignement) | entier(Qt.TextWordWrap)
    while True:
        p.setFont(police(taille, gras))
        besoin = p.fontMetrics().boundingRect(zone.toRect(), drapeaux, contenu)
        if taille <= 10 or (besoin.width() <= l + 1 and besoin.height() <= h + 1):
            break
        taille -= 1
    p.setPen(QColor(couleur))
    p.drawText(zone, drapeaux, contenu)


def lisser(p):
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
