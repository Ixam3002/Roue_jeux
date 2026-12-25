"""Images dessinées en Python et servies au QML (« image://noel/… »), plus le curseur de Noël."""

from __future__ import annotations

from urllib.parse import unquote

from PIL import Image
from PySide6.QtCore import QPointF, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QCursor,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PySide6.QtQuick import QQuickImageProvider

from roue_noel import decor_roue, dessins, dessins_rigolos, memory_logique
from roue_noel.formes import dessiner_forme
from roue_noel.personnages import HAUTEUR, LARGEUR, dessiner_personnage
from roue_noel.souviens_toi import Personnage

NB_IMAGES = 12          # images d'animation par personnage
TAILLE_ROUE = 1100


def qimage(image: Image.Image) -> QImage:
    """Convertit une image PIL en image Qt."""
    image = image.convert("RGBA")
    return QImage(image.tobytes("raw", "RGBA"), image.width, image.height, 4 * image.width,
                  QImage.Format_RGBA8888).copy()


def vue(nom: str, echelle: float, numero: int) -> Image.Image:
    module = dessins_rigolos if nom in dessins_rigolos.PERSONNAGES else dessins
    return getattr(module, nom)(numero / NB_IMAGES, echelle)


def planche(nom: str, echelle: float) -> Image.Image:
    """Les 12 images d'un personnage côte à côte (pour AnimatedSprite)."""
    vues = [vue(nom, echelle, i) for i in range(NB_IMAGES)]
    bande = Image.new("RGBA", (vues[0].width * NB_IMAGES, vues[0].height))
    for i, une_vue in enumerate(vues):
        bande.paste(une_vue, (i * une_vue.width, 0))
    return bande


def _toile(largeur: float, hauteur: float) -> tuple[QImage, QPainter]:
    image = QImage(round(largeur), round(hauteur), QImage.Format_ARGB32_Premultiplied)
    image.fill(Qt.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.Antialiasing)
    return image, p


def image_bouffee() -> QImage:
    """Tache blanche aux bords très doux : fumée et flocons."""
    image, p = _toile(64, 64)
    degrade = QRadialGradient(QPointF(32, 32), 31)
    for position, alpha in ((0, 255), (0.35, 190), (0.7, 60), (1, 0)):
        degrade.setColorAt(position, QColor(255, 255, 255, alpha))
    p.setPen(Qt.NoPen)
    p.setBrush(degrade)
    p.drawEllipse(0, 0, 64, 64)
    p.end()
    return image


def image_confetti() -> QImage:
    image, p = _toile(32, 32)
    p.fillRect(6, 10, 20, 12, QColor("#FFFFFF"))
    p.end()
    return image


def image_forme(forme: str, couleur: str) -> QImage:
    image, p = _toile(264, 264)
    p.scale(4, 4)                                   # la forme est dessinée dans une case de 66 x 66
    p.setPen(QPen(QColor("#334155"), 1.6))
    p.setBrush(QColor(couleur))
    dessiner_forme(p, forme)
    p.end()
    return image


def image_personnage(perso: Personnage) -> QImage:
    echelle = 2.2
    image, p = _toile(LARGEUR * echelle, HAUTEUR * echelle)
    dessiner_personnage(p, perso, 0, 0, echelle)
    p.end()
    return image


def url_personnage(perso: Personnage) -> str:
    return "image://noel/perso/" + "/".join(
        (perso.espece, perso.bonnet, perso.echarpe, perso.manteau, perso.posture))


def url_forme(element: memory_logique.Element) -> str:
    couleur = memory_logique.code_couleur(element).lstrip("#")
    return f"image://noel/forme/{element.forme}/{couleur}"


class ImagesNoel(QQuickImageProvider):
    """image://noel/planche/<nom>/<échelle>, /roue/<n>, /forme/…, /perso/…, /floue/<n>."""

    def __init__(self):
        super().__init__(QQuickImageProvider.Image)
        self.cases: list[str] = []
        self.floue: Image.Image | None = None
        self._memoire: dict[str, QImage] = {}

    def requestImage(self, identifiant: str, taille: QSize, _demandee: QSize) -> QImage:
        genre, *reste = unquote(identifiant).split("/")
        if genre == "roue":
            image = qimage(decor_roue.disque(self.cases).resize((TAILLE_ROUE, TAILLE_ROUE),
                                                                Image.LANCZOS))
        elif genre == "floue":
            image = qimage(self.floue) if self.floue else QImage(1, 1, QImage.Format_RGBA8888)
        else:
            if identifiant not in self._memoire:
                self._memoire[identifiant] = self._dessiner(genre, reste)
            image = self._memoire[identifiant]
        if taille is not None:
            taille.setWidth(image.width())
            taille.setHeight(image.height())
        return image

    @staticmethod
    def _dessiner(genre: str, reste: list[str]) -> QImage:
        if genre == "planche":
            return qimage(planche(reste[0], float(reste[1])))
        if genre == "couronne":
            return qimage(decor_roue.couronne().resize((TAILLE_ROUE, TAILLE_ROUE), Image.LANCZOS))
        if genre == "vue":
            return qimage(vue(reste[0], float(reste[1]), int(reste[2])))
        if genre == "bouffee":
            return image_bouffee()
        if genre == "confetti":
            return image_confetti()
        if genre == "forme":
            return image_forme(reste[0], "#" + reste[1])
        if genre == "perso":
            return image_personnage(Personnage(*reste))
        raise ValueError(f"Image inconnue : {genre}")


# ---------- curseur de la souris ----------

def curseur_sucre() -> QCursor:
    """Grande flèche rayée comme un sucre d'orge."""
    image, p = _toile(56, 64)
    fleche = QPolygonF([QPointF(x, y) for x, y in
                        ((4, 4), (4, 50), (15, 40), (23, 59), (33, 54), (25, 36), (41, 35))])
    chemin = QPainterPath()
    chemin.addPolygon(fleche)
    chemin.closeSubpath()
    p.fillPath(chemin, QColor("#FFFFFF"))
    p.setClipPath(chemin)
    p.setPen(QPen(QColor("#D5122E"), 7))
    for i in range(-2, 9):
        p.drawLine(QPointF(-10, i * 15), QPointF(60, i * 15 - 40))
    p.setClipping(False)
    p.setPen(QPen(QColor("#3B0710"), 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(chemin)
    p.end()
    return QCursor(QPixmap.fromImage(image), 4, 4)


def curseur_moufle() -> QCursor:
    """Moufle rouge, index tendu : affichée sur tout ce qui se clique."""
    image, p = _toile(60, 68)
    chemin = QPainterPath()
    chemin.addRoundedRect(14, 3, 14, 40, 7, 7)              # index
    paume = QPainterPath()
    paume.addRoundedRect(12, 24, 38, 30, 13, 13)
    pouce = QPainterPath()
    pouce.addEllipse(QPointF(11, 36), 8, 11)
    chemin = chemin.united(paume).united(pouce)
    contour = QPen(QColor("#3B0710"), 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(contour)
    p.setBrush(QColor("#D5122E"))
    p.drawPath(chemin)
    p.setBrush(QColor("#FFFFFF"))
    p.drawRoundedRect(10, 50, 42, 14, 7, 7)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#F2C14E"))
    p.drawEllipse(QPointF(33, 39), 5, 5)
    p.end()
    return QCursor(QPixmap.fromImage(image), 21, 4)
