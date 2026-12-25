"""Petite boîte à outils de dessin (PIL) et pointeur de la roue."""

from __future__ import annotations

from PIL import Image, ImageChops, ImageDraw

ROUGE, ROUGE_FONCE, OR, CONTOUR = "#C8172F", "#8E0E22", "#F2C14E", (20, 24, 40, 255)
VERT, VERT_FONCE = "#1F8A4C", "#12613A"
SS = 3  # on dessine 3 fois plus grand puis on réduit : bords lisses


def _epaissir(alpha, rayon):
    """Comme MaxFilter, mais bien plus rapide : on superpose des copies décalées."""
    for dx, dy in ((1, 0), (0, 1)):
        base = alpha
        for i in range(1, rayon + 1):
            for s in (-i, i):
                alpha = ImageChops.lighter(
                    alpha, ImageChops.offset(base, s*dx, s*dy))
    return alpha


class Pinceau:
    """Petite boîte à outils pour dessiner avec des coordonnées simples."""

    def __init__(self, largeur, hauteur, echelle):
        self.k = echelle * SS
        self.fin = (max(1, round(largeur * echelle)),
                    max(1, round(hauteur * echelle)))
        self.im = Image.new("RGBA", (self.fin[0] * SS, self.fin[1] * SS))
        self.d = ImageDraw.Draw(self.im)

    def pts(self, points):
        return [(x * self.k, y * self.k) for x, y in points]

    def ovale(self, x1, y1, x2, y2, couleur):
        self.d.ellipse([x1*self.k, y1*self.k, x2*self.k, y2*self.k], fill=couleur)

    def boule(self, x, y, r, couleur):
        self.ovale(x-r, y-r, x+r, y+r, couleur)

    def forme(self, points, couleur):
        self.d.polygon(self.pts(points), fill=couleur)

    def trait(self, points, couleur, largeur):
        self.d.line(self.pts(points), fill=couleur,
                    width=max(1, round(largeur*self.k)), joint="curve")
        for x, y in (points[0], points[-1]):   # bouts arrondis
            self.boule(x, y, largeur/2, couleur)

    def bloc(self, x1, y1, x2, y2, rayon, couleur):
        self.d.rounded_rectangle(
            [x1*self.k, y1*self.k, x2*self.k, y2*self.k],
            radius=rayon*self.k, fill=couleur)

    def finir(self, contour=True):
        """Ajoute un contour façon dessin animé puis réduit l'image."""
        im = self.im
        if contour:
            taille = max(3, int(self.k * 1.3) | 1)
            alpha = _epaissir(im.getchannel("A"), taille // 2)
            fond = Image.new("RGBA", im.size, CONTOUR)
            fond.putalpha(alpha)
            fond.alpha_composite(im)
            im = fond
        return im.resize(self.fin, Image.LANCZOS)


def pointeur(echelle: float) -> Image.Image:
    """Aiguille de la roue : goutte rouge cerclée d'or, coiffée de houx (la pointe est en bas, au milieu)."""
    p = Pinceau(140, 170, echelle)
    for marge, couleur in ((0, "#B97E17"), (4, OR), (12, ROUGE_FONCE), (15, ROUGE)):
        r = 46 - marge
        p.boule(70, 62, r, couleur)
        p.forme([(70-r*.97, 74), (70+r*.97, 74), (70, 166-marge*1.9)], couleur)
    p.ovale(46, 38, 64, 60, "#F27A88")
    for s in (-1, 1):                                               # houx
        x = 70 + s*27
        p.forme([(70, 26), (x-s*14, 10), (x-s*2, 14), (x+s*8, 5), (x+s*14, 14), (x+s*27, 17), (x+s*15, 25),
                 (x+s*12, 34), (x, 30), (x-s*12, 36)], VERT)
        p.trait([(74 if s > 0 else 66, 25), (x+s*14, 19)], VERT_FONCE, 2)
    for x, y in ((62, 26), (78, 26), (70, 14)):
        p.boule(x, y, 8, ROUGE)
        p.boule(x-2, y-3, 2.2, "#FFC2C9")
    return p.finir()
