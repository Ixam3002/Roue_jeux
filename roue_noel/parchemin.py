"""Parchemins, grand livre et boutons des fenêtres de Noël (dessinés avec PIL)."""

import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from roue_noel import dessins

# Choisissez votre modèle :
#   "A1" guirlande lumineuse    "A2" sucres d'orge
#   "A3" rouleau royal          "A4" le grand livre
STYLE = "A1"

ROUGE = "#B3122E"
ROUGE_FONCE = "#8E0E22"
SAPIN = "#146B3A"
OR = "#F2C14E"
OR_CLAIR = "#FFD86B"
MARINE = "#0F2148"
CREME = "#FFF4DC"
LAMPES = ["#FF4D4D", "#FFE066", "#5CE1E6", "#7CFF6B"]

# Une couleur par joueur, dans l'ordre d'inscription (16 différentes)
JOUEURS = [
    "#C8172F", "#2563C9", "#146B3A", "#7E45C4",    # rouge, bleu, sapin, violet
    "#EE7A14", "#0F9AA0", "#E2508F", "#D9A213",    # orange, turquoise, rose, or
    "#17255A", "#69A82A", "#7A4A26", "#58B7E8",    # nuit, pomme, cannelle, glace
    "#6E0F2C", "#8D99AB", "#2E2E36", "#F2877A",    # bordeaux, argent, charbon, corail
]


def couleur_joueur(numero):
    return JOUEURS[numero % len(JOUEURS)]


def teinte(couleur, autre, part):
    """Mélange deux couleurs (part = proportion de la seconde)."""
    return "#" + "".join(
        f"{round(int(couleur[i:i+2], 16)*(1-part) + int(autre[i:i+2], 16)*part):02x}"
        for i in (1, 3, 5))


def encre_sur(couleur):
    """Texte foncé sur les couleurs claires, blanc sur les autres."""
    r, v, b = (int(couleur[i:i+2], 16) for i in (1, 3, 5))
    return "#24170A" if 0.299*r + 0.587*v + 0.114*b > 145 else "#FFFFFF"


MARGE = 44      # place libre autour du corps pour les tringles et décorations
SS = 2          # dessiné 2 fois plus grand puis réduit : bords lisses


class _Toile:
    def __init__(self, largeur, hauteur, e):
        self.k = e * SS
        self.fin = (round(largeur * e), round(hauteur * e))
        self.im = Image.new("RGBA", (self.fin[0] * SS, self.fin[1] * SS))
        self.d = ImageDraw.Draw(self.im)

    def p(self, *v):
        return [a * self.k for a in v]

    def bloc(self, x1, y1, x2, y2, r, fill, outline=None, ep=0):
        self.d.rounded_rectangle(self.p(x1, y1, x2, y2), radius=r*self.k,
                                 fill=fill, outline=outline,
                                 width=round(ep*self.k))

    def rond(self, x, y, r, fill, outline=None, ep=0):
        self.d.ellipse(self.p(x-r, y-r, x+r, y+r), fill=fill, outline=outline,
                       width=round(ep*self.k))

    def forme(self, points, fill, outline=None, ep=2):
        pts = [(x*self.k, y*self.k) for x, y in points]
        self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + pts[:2], fill=outline, width=round(ep*self.k),
                        joint="curve")

    def trait(self, points, fill, ep):
        self.d.line([(x*self.k, y*self.k) for x, y in points], fill=fill,
                    width=max(1, round(ep*self.k)), joint="curve")

    def lueur(self, x, y, r, couleur):
        masque = Image.new("L", self.im.size)
        ImageDraw.Draw(masque).ellipse(self.p(x-r, y-r, x+r, y+r), fill=170)
        calque = Image.new("RGBA", self.im.size, couleur)
        calque.putalpha(masque.filter(ImageFilter.GaussianBlur(r*0.45*self.k)))
        self.im.alpha_composite(calque)
        self.d = ImageDraw.Draw(self.im)

    def ombre(self, x1, y1, x2, y2, flou=14):
        masque = Image.new("L", self.im.size)
        ImageDraw.Draw(masque).rectangle(self.p(x1, y1+8, x2, y2+8), fill=150)
        calque = Image.new("RGBA", self.im.size, "#050B1C")
        calque.putalpha(masque.filter(ImageFilter.GaussianBlur(flou*self.k)))
        self.im.alpha_composite(calque)
        self.d = ImageDraw.Draw(self.im)

    def papier(self, x1, y1, x2, y2):
        """Parchemin grainé, plus foncé sur les bords."""
        w, h = round((x2-x1)*self.k), round((y2-y1)*self.k)
        clair = Image.new("RGB", (w, h), "#ECD9AC")
        masque = Image.new("L", (w, h), 0)
        m = 20*self.k
        ImageDraw.Draw(masque).rectangle([m, m*0.6, w-m, h-m*0.6], fill=255)
        masque = masque.filter(ImageFilter.GaussianBlur(14*self.k))
        im = Image.composite(clair, Image.new("RGB", (w, h), "#C49C66"), masque)
        grain = Image.effect_noise((w//3+1, h//3+1), 9).resize((w, h))
        im = ImageChops.add(im, Image.merge("RGB", [grain]*3), 1, -128)
        self.im.paste(im, (round(x1*self.k), round(y1*self.k)))

    def houx(self, x, y):
        for angle, long_ in ((180, 32), (0, 32), (270, 26)):
            a = math.radians(angle)
            ux, uy = math.cos(a), math.sin(a)
            pts = []
            for cote in (1, -1):
                serie = [(0, 0), (.22, .30), (.36, .18), (.55, .36),
                         (.70, .16), (.84, .20), (1, 0)]
                if cote < 0:
                    serie = serie[::-1]
                pts += [(x + ux*long_*t - uy*long_*l*cote,
                         y + uy*long_*t + ux*long_*l*cote) for t, l in serie]
            self.forme(pts, "#1F8A4C", "#0E5030", 1.2)
        for dx, dy in ((-6, 3), (6, 3), (0, 11)):
            self.rond(x+dx, y+dy, 6, "#D5172F", "#7A0C20", 1)
            self.rond(x+dx-2, y+dy-2, 1.6, "white")

    def finir(self):
        return self.im.resize(self.fin, Image.LANCZOS)


def _tringle(t, x1, x2, y, style):
    if style == "A2":                       # sucre d'orge
        l, h = round((x2-x1)*t.k), round(26*t.k)
        bande = Image.new("RGB", (l, h), "#FFF8F0")
        d = ImageDraw.Draw(bande)
        pas = 24*t.k
        for i in range(-2, int(l/pas)+3):
            x = i*pas
            d.polygon([(x, h), (x+h, 0), (x+h+pas/2, 0), (x+pas/2, h)],
                      fill="#C8172F")
        masque = Image.new("L", (l, h))
        ImageDraw.Draw(masque).rounded_rectangle(
            [0, 0, l-1, h-1], radius=h/2, fill=255)
        t.im.paste(bande, (round(x1*t.k), round((y-13)*t.k)), masque)
        t.bloc(x1, y-13, x2, y+13, 13, None, ROUGE_FONCE, 2)
        return
    t.bloc(x1, y-13, x2, y+13, 11, "#D9B070", "#5A3A18", 2)
    t.bloc(x1+14, y-9, x2-14, y-3, 3, "#F4DCA8")
    for x in (x1+2, x2-2):
        t.rond(x, y, 13, "#8A5A28", OR_CLAIR, 3)


def _noeud(t, x, y):
    for s in (-1, 1):
        t.forme([(x, y), (x+s*25, y-14), (x+s*25, y+14)], "#C8172F", OR, 2)
    t.rond(x, y, 8, OR_CLAIR)


@lru_cache(maxsize=32)
def rouleau(largeur, hauteur, e, style, ruban=False):
    """Parchemin déroulé. Le corps (largeur x hauteur) commence à (MARGE, MARGE).

    ruban : bandeau rouge derrière le titre (modèle A3).
    """
    t = _Toile(largeur + 2*MARGE, hauteur + 2*MARGE, e)
    x1, y1, x2, y2 = MARGE, MARGE, MARGE+largeur, MARGE+hauteur
    g, d = x1-18, x2+18                     # bouts des tringles
    t.ombre(x1-10, y1, x2+10, y2)

    if style == "A4":                       # le grand livre
        t.bloc(x1-16, y1-14, x2+16, y2+14, 14, ROUGE_FONCE, OR_CLAIR, 4)
        t.papier(x1, y1, x2, y2)
        milieu = (x1+x2)/2
        t.forme([(milieu-14, y2+2), (milieu+14, y2+2), (milieu+14, y2+32),
                 (milieu, y2+22), (milieu-14, y2+32)], SAPIN, OR_CLAIR, 2)
        t.houx(x1-12, y1-12)
        t.houx(x2+12, y1-12)
        return t.finir()

    t.papier(x1, y1, x2, y2)
    if style == "A3":
        for m in (10, 16):
            t.bloc(x1+m, y1+8, x2-m, y2-m, 2, None, "#C9952E", 1.5)
    _tringle(t, g, d, y1, style)
    _tringle(t, g, d, y2, style)

    if style == "A1":                       # guirlande lumineuse
        for y in (y1, y2):
            fil = [(g+14 + (d-g-28)*i/80,
                    y - 2 + 10*abs(math.sin(i*math.pi/16))) for i in range(81)]
            t.trait(fil, SAPIN, 3)
            for i in range(5):
                x = g+40 + (d-g-80)*i/4
                coul = LAMPES[i % 4]
                t.lueur(x, y+15, 15, coul)
                t.d.ellipse(t.p(x-6, y+7, x+6, y+24), fill=coul)
        t.houx(g+16, y1-10)
        t.houx(d-16, y1-10)
    elif style == "A2":
        _noeud(t, g+34, y1)
        _noeud(t, d-34, y1)
    elif style == "A3":
        t.rond(x2-18, y2-14, 27, ROUGE, "#6E0A1A", 4)
        etoile = [(x2-18 + (15 if i % 2 == 0 else 6.5)*math.cos(math.radians(36*i-90)),
                   y2-14 + (15 if i % 2 == 0 else 6.5)*math.sin(math.radians(36*i-90)))
                  for i in range(10)]
        t.forme(etoile, OR_CLAIR)
        if ruban:
            y = y1 + 34
            for s, x in ((-1, x1), (1, x2)):
                t.forme([(x-s*40, y-18), (x+s*24, y-18), (x+s*8, y),
                         (x+s*24, y+18), (x-s*40, y+18)], ROUGE_FONCE, OR, 1.5)
                gx = x+s*12
                t.trait([(gx, y+18), (gx, y+38)], OR_CLAIR, 2)
                t.rond(gx, y+42, 8, OR_CLAIR)
                for k in range(-2, 3):
                    t.trait([(gx, y+46), (gx+k*4, y+64)], OR_CLAIR, 2)
            t.bloc(x1+14, y-25, x2-14, y+25, 6, ROUGE, OR_CLAIR, 3)
    return t.finir()


@lru_cache(maxsize=32)
def pastille(largeur, hauteur, e, fond, bord, rayon=None):
    """Bouton ou champ aux bouts arrondis."""
    t = _Toile(largeur, hauteur, e)
    t.bloc(0, 0, largeur, hauteur, rayon or hauteur/2, fond, bord, 2)
    return t.finir()


@lru_cache(maxsize=64)
def bouton_joueur(largeur, hauteur, e, couleur):
    """Bouton à la couleur du joueur, avec de la neige posée dessus."""
    t = _Toile(largeur, hauteur + 8, e)
    t.bloc(1, 9, largeur-1, hauteur+7, 16, teinte(couleur, "#000000", .45))
    t.bloc(1, 5, largeur-1, hauteur+3, 16, couleur, OR_CLAIR, 2.5)
    # la neige : un bandeau et quelques coulures arrondies
    t.bloc(12, 2, largeur-12, 11, 4.5, "#FFFFFF")
    for i, x in enumerate(range(18, largeur-12, 15)):
        t.rond(x, 9, (5, 3.5, 4.5, 3)[i % 4], "#FFFFFF")
    for x in (12, largeur-12):
        t.rond(x, 8, 5, "#FFFFFF")
    return t.finir()


def fond(largeur, hauteur, e):
    """Le même paysage que dans le jeu, avec guirlande et cadre rouge et or."""
    w, h = round(largeur*e), round(hauteur*e)
    cote = round(w*0.33)
    paysage, _ = dessins.paysage(w, h, e, [(0, cote), (w-cote, w)])
    im = paysage.convert("RGB")
    d = ImageDraw.Draw(im)
    hasard = random.Random(3)
    for _ in range(110):                    # neige immobile
        x, y = hasard.uniform(0, w), hasard.uniform(0, h*0.75)
        r = hasard.choice([0.8, 1.2, 1.8])*e
        d.ellipse([x-r, y-r, x+r, y+r], fill="#E8F2FF")
    pas = w / 6
    for i in range(6):
        d.arc([i*pas, -10*e, (i+1)*pas, 18*e], 0, 180, fill=SAPIN,
              width=round(3*e))
    for i in range(12):
        x = (i+0.5)*w/12
        d.ellipse([x-6*e, 15*e, x+6*e, 33*e], fill=LAMPES[i % 4])
    d.rectangle([0, 0, w-1, h-1], outline=ROUGE, width=round(8*e))
    d.rectangle([8*e, 8*e, w-8*e, h-8*e], outline=OR, width=round(3*e))
    return im
