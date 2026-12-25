"""Tous les dessins de la roue de Noël : paysage et personnages animés."""

import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROUGE = "#C8172F"
ROUGE_FONCE = "#8E0E22"
SAPIN = "#146B3A"
OR = "#F2C14E"
BLANC = "#FFFFFF"
NOIR = "#1C2230"
CONTOUR = (20, 24, 40, 255)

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


# ============================================================
# RENNE (galope, écharpe au vent, nez qui brille)
# ============================================================

def _renne(p, ox, oy, phase, e=1.0, nez_rouge=True):
    a = phase * 2 * math.pi

    def P(x, y):
        return (ox + x*e, oy + y*e)

    def ovale(x1, y1, x2, y2, c):
        p.ovale(*P(x1, y1), *P(x2, y2), c)

    def trait(points, c, l):
        p.trait([P(*q) for q in points], c, l*e)

    def forme(points, c):
        p.forme([P(*q) for q in points], c)

    brun, fonce, ventre = "#A2673C", "#7C4A2A", "#E9C79B"
    bois, sabot = "#F0D5A8", "#3B2418"

    def patte(x, decalage, couleur):
        balance = math.sin(a + decalage)
        leve = max(0, math.cos(a + decalage)) * 9
        genou = (x + balance*9, 92 - leve*0.4)
        pied = (x + balance*18, 111 - leve)
        trait([(x, 76), genou, pied], couleur, 10)
        ovale(pied[0]-6, pied[1]-4, pied[0]+8, pied[1]+5, sabot)

    patte(62, math.pi, fonce)          # pattes du fond
    patte(130, math.pi*1.5, fonce)

    # queue qui remue
    q = math.sin(a*2) * 3
    ovale(26, 46+q, 46, 66+q, ventre)

    ovale(36, 49, 150, 94, brun)       # corps
    ovale(60, 70, 132, 93, ventre)

    patte(56, 0, brun)                 # pattes de devant
    patte(136, math.pi*0.5, brun)

    trait([(134, 70), (152, 42)], brun, 27)   # cou

    # bois
    for bx in (148, 170):
        sens = -1 if bx == 148 else 1
        trait([(bx, 28), (bx+sens*7, 12), (bx+sens*19, 6)], bois, 6)
        trait([(bx+sens*7, 13), (bx+sens*3, 1)], bois, 5)

    forme([(140, 36), (120, 22), (146, 27)], brun)   # oreille
    forme([(139, 33), (127, 26), (143, 28)], "#F2A9A0")

    ovale(134, 24, 184, 72, brun)      # tête
    ovale(158, 45, 196, 72, ventre)    # museau

    # oeil (il cligne)
    if 0.70 < phase < 0.82:
        trait([(158, 41), (169, 41)], NOIR, 2.5)
    else:
        ovale(158, 33, 170, 48, BLANC)
        ovale(162, 37, 169, 46, NOIR)
        ovale(165, 38, 168, 41, BLANC)

    trait([(172, 66), (180, 68), (187, 64)], fonce, 2)   # sourire

    if nez_rouge:
        halo = 9 + 2*math.sin(a*2)
        ovale(189-halo, 54-halo, 189+halo, 54+halo, "#FF8A8A")
        ovale(182, 47, 196, 61, "#E8102A")
    else:
        ovale(182, 48, 196, 60, "#4A2B1B")
    ovale(185, 49, 189, 53, BLANC)

    # écharpe qui flotte
    v = math.sin(a) * 5
    forme([(136, 66), (116, 68+v), (96, 62-v), (99, 76-v),
           (118, 82+v), (142, 76)], ROUGE_FONCE)
    trait([(134, 64), (148, 73), (162, 68)], ROUGE, 10)
    for gx, gy in ((143, 72), (155, 72)):
        ovale(gx-4, gy-4, gx+4, gy+4, OR)     # grelots


def renne(phase, echelle):
    p = Pinceau(215, 130, echelle)
    saut = -abs(math.sin(phase*2*math.pi)) * 4
    _renne(p, 6, 10+saut, phase)
    return p.finir()


# ============================================================
# PINGOUIN (se dandine et bat des ailes)
# ============================================================

def pingouin(phase, echelle):
    a = phase * 2 * math.pi
    pas = math.sin(a)
    p = Pinceau(130, 150, echelle)

    for x, sens in ((42, 1), (82, -1)):              # pattes
        leve = max(0, pas*sens) * 8
        p.ovale(x-17, 128-leve, x+19, 143-leve, "#F7A823")

    bat = math.sin(a*2) * 13                          # ailes
    p.forme([(38, 68), (9, 92-bat), (8, 103-bat), (36, 101)], "#24344F")
    p.forme([(88, 68), (117, 92-bat), (118, 103-bat), (90, 101)], "#24344F")

    p.ovale(27, 30, 99, 136, "#2B3D5C")               # corps
    p.ovale(39, 62, 87, 130, BLANC)                   # ventre
    p.ovale(36, 42, 65, 74, BLANC)                    # visage
    p.ovale(61, 42, 90, 74, BLANC)

    if 0.45 < phase < 0.56:
        for x in (52, 75):
            p.trait([(x-5, 56), (x+5, 56)], NOIR, 2.5)
    else:
        for x in (52, 75):
            p.ovale(x-5, 49, x+5, 62, NOIR)
            p.boule(x+2, 53, 2, BLANC)

    p.boule(43, 67, 5, "#FFB3B3")
    p.boule(83, 67, 5, "#FFB3B3")
    p.forme([(55, 64), (72, 64), (64, 77)], "#F7A823")

    v = math.sin(a + 1) * 4                           # écharpe
    p.forme([(36, 85), (20+v, 112), (33+v, 117), (49, 92)], ROUGE_FONCE)
    p.bloc(33, 80, 93, 94, 7, ROUGE)
    for x in (48, 66, 82):
        p.trait([(x, 82), (x-3, 92)], OR, 3)

    bx = 90 + math.sin(a*2) * 3                       # bonnet
    p.forme([(36, 40), (50, 14), (74, 7), (bx+6, 26), (88, 42)], ROUGE)
    p.bloc(33, 34, 93, 47, 6, BLANC)
    p.boule(bx+7, 29, 9, BLANC)

    im = p.finir()
    return im.rotate(pas*6, Image.BICUBIC,
                     center=(im.width/2, im.height*0.93))


def _pere_noel(p, y, a):
    # Père Noël : bras qui salue
    salut = math.sin(a*2) * 9
    p.trait([(166, 76+y), (188, 58+y), (192+salut, 38+y)], ROUGE, 13)
    p.boule(192+salut, 34+y, 8, "#2E7D4F")
    p.boule(191+salut, 43+y, 7, BLANC)

    p.bloc(112, 66+y, 172, 120+y, 22, ROUGE)          # manteau
    p.boule(142, 50+y, 24, "#F6C9A8")                 # tête
    for bx, by, r in ((124, 64, 11), (136, 72, 13), (150, 72, 13),
                      (161, 63, 11), (143, 80, 9)):
        p.boule(bx, by+y, r, BLANC)                   # barbe
    p.ovale(128, 54+y, 144, 65+y, BLANC)              # moustache
    p.ovale(141, 54+y, 158, 65+y, BLANC)
    p.boule(143, 53+y, 6, "#F08C84")                  # nez
    for x in (134, 154):
        p.boule(x, 45+y, 3.2, NOIR)

    bout = math.sin(a) * 6                            # bonnet
    p.forme([(118, 36+y), (132, 10+y), (156, 8+y), (166, 36+y)], ROUGE)
    p.trait([(138, 14+y), (112, 18+y+bout)], ROUGE, 13)
    p.boule(106, 20+y+bout, 9, BLANC)
    p.bloc(116, 30+y, 168, 41+y, 5, BLANC)


def pere_noel(phase, echelle):
    """Le Père Noël seul (pour la fenêtre d'inscription)."""
    p = Pinceau(214, 122, echelle)
    _pere_noel(p, 0, phase * 2 * math.pi)
    im = p.finir()
    return im.crop((round(96*echelle), 0, im.width, im.height))


# ============================================================
# TRAINEAU (rennes au galop, Père Noël qui salue)
# ============================================================

def traineau(phase, echelle):
    a = phase * 2 * math.pi
    p = Pinceau(470, 170, echelle)
    houle = math.sin(a) * 3

    # traînée d'étoiles scintillantes
    for i in range(9):
        t = (i/9 + phase) % 1
        x = 70 - t*66
        y = 108 + houle + math.sin(i*2.4)*24*t
        r = 7*(1-t) + 1.5
        p.forme([(x, y-r), (x+r*.3, y-r*.3), (x+r, y), (x+r*.3, y+r*.3),
                 (x, y+r), (x-r*.3, y+r*.3), (x-r, y), (x-r*.3, y-r*.3)], OR)

    # rênes
    p.trait([(196, 90+houle), (268, 100), (372, 92)], "#C9952E", 3)

    # les deux rennes, décalés pour un galop naturel
    for x, decal, rouge in ((235, 0.35, False), (342, 0, True)):
        ph = (phase + decal) % 1
        saut = -abs(math.sin(ph*2*math.pi)) * 6
        _renne(p, x, 52+saut, ph, 0.6, rouge)

    y = houle
    # hotte et cadeaux
    for x1, y1, c, r in ((68, 44, SAPIN, OR), (94, 34, "#2F6FD0", BLANC)):
        p.bloc(x1, y1+y, x1+28, y1+30+y, 3, c)
        p.trait([(x1+14, y1+2+y), (x1+14, y1+28+y)], r, 5)
        p.boule(x1+9, y1-1+y, 5, r)
        p.boule(x1+19, y1-1+y, 5, r)
    p.ovale(52, 58+y, 112, 116+y, "#A87444")
    p.trait([(68, 66+y), (96, 66+y)], OR, 4)

    _pere_noel(p, y, a)

    # corps du traîneau
    p.forme([(44, 80+y), (62, 92+y), (158, 92+y), (188, 74+y), (210, 68+y),
             (206, 112+y), (188, 130+y), (70, 130+y), (50, 114+y)], ROUGE)
    p.trait([(44, 80+y), (62, 92+y), (158, 92+y), (188, 74+y), (210, 68+y)], OR, 6)
    p.trait([(68, 112+y), (106, 120+y), (150, 110+y), (192, 112+y)], OR, 3)
    for x in (84, 128, 172):
        p.boule(x, 106+y, 5, OR)

    # patins
    for x in (82, 164):
        p.trait([(x, 130+y), (x, 148+y)], "#C9952E", 6)
    p.trait([(46, 148+y), (188, 148+y), (212, 140+y), (216, 126+y),
             (206, 122+y)], OR, 7)

    return p.finir()


# ============================================================
# BONHOMME DE NEIGE (salue et cligne des yeux)
# ============================================================

def bonhomme(phase, echelle):
    a = phase * 2 * math.pi
    p = Pinceau(150, 190, echelle)
    bois = "#6B4226"
    salut = math.sin(a*2) * 9

    p.trait([(50, 98), (22, 112), (10, 104)], bois, 5)            # bras fixe
    p.trait([(100, 98), (126, 80), (132+salut, 58)], bois, 5)     # bras qui salue
    p.boule(132+salut, 54, 9, ROUGE)                              # moufle

    p.boule(75, 146, 40, "#F4F9FF")
    p.boule(75, 101, 30, "#FAFDFF")
    p.boule(75, 58, 25, BLANC)
    for y in (100, 114, 138):
        p.boule(75, y, 4, NOIR)

    if 0.60 < phase < 0.72:
        for x in (66, 84):
            p.trait([(x-4, 52), (x+4, 52)], NOIR, 2.5)
    else:
        for x in (66, 84):
            p.boule(x, 52, 3.8, NOIR)
    p.forme([(74, 58), (101, 65), (74, 68)], "#F28C28")           # carotte
    for x, y in ((63, 70), (69, 74), (76, 75), (83, 73)):
        p.boule(x, y, 2, NOIR)

    v = math.sin(a) * 4                                           # écharpe
    p.forme([(56, 80), (38+v, 112), (52+v, 116), (68, 85)], "#0F5530")
    p.bloc(50, 75, 100, 87, 6, SAPIN)

    p.bloc(48, 31, 102, 39, 3, NOIR)                              # chapeau
    p.bloc(58, 5, 92, 34, 4, NOIR)
    p.bloc(58, 24, 92, 31, 1, ROUGE)
    return p.finir()


# ============================================================
# LAPIN (bondit)
# ============================================================

def lapin(phase, echelle):
    bond = math.sin(phase * math.pi)
    p = Pinceau(110, 120, echelle)
    y = -bond * 24
    poil, clair = "#B98F6B", "#F3E3CF"

    p.boule(22, 86+y, 10, BLANC)                                  # queue
    p.ovale(24, 66+y, 78, 108+y, poil)
    p.ovale(20+bond*6, 100+y, 52+bond*6, 114+y, poil)             # pattes
    p.ovale(62-bond*4, 101+y, 86-bond*4, 113+y, poil)
    for x, pench in ((62, -10), (78, 2)):                         # oreilles
        p.trait([(x+5, 50+y), (x+pench*(0.5+bond), 18+y)], poil, 12)
        p.trait([(x+4, 45+y), (x+pench*(0.5+bond), 22+y)], "#F2A9A0", 5)
    p.boule(72, 62+y, 22, poil)
    p.ovale(72, 63+y, 96, 80+y, clair)
    p.boule(80, 56+y, 4, NOIR)
    p.boule(94, 68+y, 3.5, "#E0607A")
    p.trait([(56, 80+y), (84, 84+y)], ROUGE, 8)
    p.trait([(60, 80+y), (38, 74+y+bond*10)], ROUGE, 7)
    return p.finir()


# ============================================================
# LUTIN (réfléchit à la question)
# ============================================================

def lutin(phase, echelle):
    a = phase * 2 * math.pi
    y = math.sin(a) * 3
    p = Pinceau(170, 170, echelle)
    peau, vert, fonce = "#F6C9A8", "#1F8A4C", "#12613A"

    for x in (60, 88):                                            # jambes
        p.trait([(x, 130), (x, 150)], ROUGE, 12)
        p.ovale(x-14, 145, x+12, 160, fonce)
    p.bloc(48, 88+y, 100, 138+y, 16, vert)                        # tunique
    p.bloc(48, 118+y, 100, 127+y, 2, NOIR)
    p.bloc(68, 116+y, 80, 129+y, 2, OR)
    p.trait([(54, 98+y), (34, 118+y)], vert, 11)                  # bras
    p.trait([(96, 100+y), (108, 108+y), (90, 88+y)], vert, 11)    # main au menton
    p.boule(34, 120+y, 7, peau)
    for sens, x in ((-1, 47), (1, 101)):                          # oreilles
        p.forme([(x, 56+y), (x+sens*20, 45+y), (x, 72+y)], peau)
    p.boule(74, 64+y, 29, peau)
    p.forme([(44, 50+y), (66, 8+y), (112, 22+y), (104, 50+y)], vert)
    p.boule(114, 25+y+math.sin(a*2)*3, 8, OR)
    p.bloc(43, 40+y, 105, 52+y, 5, ROUGE)
    if 0.55 < phase < 0.67:
        for x in (63, 85):
            p.trait([(x-5, 63+y), (x+5, 63+y)], NOIR, 2.5)
    else:
        for x in (63, 85):
            p.ovale(x-4, 57+y, x+4, 69+y, NOIR)
    p.boule(55, 75+y, 5, "#FF9C9C")
    p.boule(93, 75+y, 5, "#FF9C9C")
    p.trait([(66, 79+y), (74, 83+y), (82, 79+y)], "#8A3B2E", 2.5)
    p.boule(90, 88+y, 7, peau)

    # bulle avec un point d'interrogation
    b = math.sin(a*2) * 3
    p.boule(118, 62+b, 4, BLANC)
    p.boule(142, 38+b, 24, BLANC)
    p.trait([(134, 31+b), (138, 24+b), (147, 24+b), (151, 31+b),
             (142, 39+b), (142, 43+b)], ROUGE, 5)
    p.boule(142, 53+b, 3.5, ROUGE)
    return p.finir()


# ============================================================
# CADEAU MYSTÈRE (saute et s'entrouvre : mini-jeu)
# ============================================================

def cadeau(phase, echelle):
    a = phase * 2 * math.pi
    p = Pinceau(170, 170, echelle)
    saut = -abs(math.sin(a)) * 10
    ouvre = max(0, math.sin(a)) * 16

    for i in range(7):                                            # étoiles
        ang = math.radians(-180 + 30*i)
        d = 60 + 14*((phase*2 + i/7) % 1)
        p.boule(85 + d*math.cos(ang), 95 + d*math.sin(ang), 4,
                (OR, "#5CE1E6", "#FF7A7A")[i % 3])
    p.bloc(45, 85+saut, 125, 160+saut, 6, "#6C3FB4")              # boîte
    p.bloc(77, 85+saut, 93, 160+saut, 1, OR)
    y = 68 + saut - ouvre
    p.bloc(38, y, 132, y+22, 5, "#8656D6")                        # couvercle
    p.bloc(77, y, 93, y+22, 1, OR)
    for x in (68, 102):                                           # noeud
        p.ovale(x-18, y-20, x+18, y+4, OR)
        p.ovale(x-8, y-14, x+8, y-3, "#C9952E")
    p.boule(85, y-4, 8, OR)
    return p.finir()


@lru_cache(maxsize=None)
def image(nom, numero, echelle, nombre=12):
    """Une image d'animation, dessinée une seule fois puis gardée en mémoire."""
    return globals()[nom](numero/nombre, echelle)


# ============================================================
# PAYSAGE (un seul décor pour toute la fenêtre)
# ============================================================
def paysage(w, h, e, zones):
    """Renvoie (image, positions des petites lumières des sapins)."""
    """zones = [(x_debut, x_fin), ...] : les places libres autour de la roue."""
    hasard = random.Random(25)          # toujours le même paysage
    k = 1.5                             # lissage (2 = plus fin mais plus lent)
    W, H = round(w*k), round(h*k)
    E = e*k

    # ciel en dégradé doux : bleu nuit vers bleu clair à l'horizon
    haut, bas = (9, 22, 58), (66, 112, 176)
    colonne = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i/255
        colonne.putpixel((0, i), tuple(
            round(haut[j]*(1-t) + bas[j]*t) for j in range(3)))
    im = colonne.resize((W, H), Image.BILINEAR)

    # lune et halo
    halo = Image.new("L", (W, H), 0)
    lx, ly, lr = W*0.09, 175*E, 30*E
    ImageDraw.Draw(halo).ellipse([lx-lr*1.8, ly-lr*1.8, lx+lr*1.8, ly+lr*1.8], fill=90)
    halo = halo.filter(ImageFilter.GaussianBlur(lr*0.7))
    im.paste(Image.new("RGB", (W, H), "#BFD7FF"), (0, 0), halo)
    d = ImageDraw.Draw(im)
    d.ellipse([lx-lr, ly-lr, lx+lr, ly+lr], fill="#FFF4CC")
    for cx, cy, r in ((-9, -6, 6), (8, 8, 8), (10, -12, 4)):
        d.ellipse([lx+(cx-r)*E, ly+(cy-r)*E, lx+(cx+r)*E, ly+(cy+r)*E], fill="#F1E2AD")

    for _ in range(90):                 # étoiles
        x, y = hasard.uniform(0, W), hasard.uniform(40*E, H*0.6)
        r = hasard.choice([0.6, 0.8, 1.1, 1.5])*E
        d.ellipse([x-r, y-r, x+r, y+r], fill="#CFE3FF")

    for _ in range(22):                 # étoiles à quatre branches
        x, y = hasard.uniform(0, W), hasard.uniform(50*E, H*0.5)
        r = hasard.uniform(4, 9)*E
        d.polygon([(x, y-r), (x+r*.18, y-r*.18), (x+r, y), (x+r*.18, y+r*.18),
                   (x, y+r), (x-r*.18, y+r*.18), (x-r, y), (x-r*.18, y-r*.18)],
                  fill="#FFF3C4")

    # grande étoile de Noël avec son halo
    ex, ey = W*0.77, 88*E
    eclat = Image.new("L", (W, H), 0)
    ImageDraw.Draw(eclat).ellipse([ex-34*E, ey-34*E, ex+34*E, ey+34*E], fill=130)
    eclat = eclat.filter(ImageFilter.GaussianBlur(16*E))
    im.paste(Image.new("RGB", (W, H), "#FFE9A8"), (0, 0), eclat)
    d = ImageDraw.Draw(im)
    for grand, petit, couleur in ((44, 5, "#FFE9A8"), (18, 6, "#FFFDF2")):
        g, p_ = grand*E, petit*E
        d.polygon([(ex, ey-g), (ex+p_, ey-p_), (ex+g*.7, ey), (ex+p_, ey+p_),
                   (ex, ey+g*1.3), (ex-p_, ey+p_), (ex-g*.7, ey), (ex-p_, ey-p_)],
                  fill=couleur)

    sol = H - 125*E

    # montagnes : les neiges suivent la forme des sommets
    def montagne(cx, sommet, demi, couleur, neige):
        base = sol + 30*E
        d.polygon([(cx-demi, base), (cx, sommet), (cx+demi, base)], fill=couleur)
        t = 0.24
        g = (cx-demi*t, sommet+(base-sommet)*t)
        dr = (cx+demi*t, g[1])
        creux = (base-sommet)*0.05
        d.polygon([(cx, sommet), dr,
                   (cx+demi*t*0.45, g[1]-creux), (cx, g[1]+creux),
                   (cx-demi*t*0.45, g[1]-creux), g], fill=neige)

    for part, ht, demi in ((0.02, .30, .17), (0.34, .38, .22),
                           (0.66, .33, .20), (0.98, .40, .18)):
        montagne(W*part, sol-H*ht, W*demi, "#1F4273", "#9FBDE2")
    for part, ht, demi in ((0.17, .24, .17), (0.52, .18, .18), (0.83, .25, .19)):
        montagne(W*part, sol-H*ht, W*demi, "#2B5A8E", "#D3E6F8")

    # collines de neige (un seul sol, deux reliefs)
    def colline(y0, amplitude, frequence, decalage, couleur):
        pts = [(x, y0 + amplitude*math.sin(x/W*math.pi*frequence + decalage))
               for x in range(0, W+20, 20)]
        d.polygon(pts + [(W, H), (0, H)], fill=couleur)

    colline(sol+12*E, 14*E, 3.0, 0.5, "#B9D3EE")

    lumieres = []

    def sapin(x, base, ht):
        larg = ht * 0.34

        # 1. Tronc (légèrement masqué en haut par le dernier étage)
        tronc_haut = base - ht * 0.18
        d.rectangle([x - ht * 0.055, tronc_haut, x + ht * 0.055, base], fill="#6B3F22")

        # 2. Trois étages de branches : du sommet (n=0) vers la base (n=2)
        couleurs_branches = ("#1B7A45", "#166B3C", "#115C33")
        etages = []
        for n in range(3):
            haut_n = base - ht + n * (ht * 0.24)
            bas_n = haut_n + ht * 0.38
            if n == 2:
                bas_n = min(bas_n, base - ht * 0.08)
            demi = larg * (0.55 + n * 0.24)

            d.polygon(
                [(x, haut_n), (x + demi, bas_n), (x - demi, bas_n)],
                fill=couleurs_branches[n],
            )
            etages.append((n, haut_n, bas_n, demi))

        # 3. Neige, guirlandes, boules et lumières (au-dessus des polygones)
        for n, haut_n, bas_n, demi in etages:
            h_etage = bas_n - haut_n

            # Neige sur le bord inférieur de l'étage
            d.line(
                [
                    (x - demi * 0.92, bas_n - 2 * E),
                    (x - demi * 0.45, bas_n - h_etage * 0.12),
                    (x, bas_n - E),
                    (x + demi * 0.45, bas_n - h_etage * 0.12),
                    (x + demi * 0.92, bas_n - 2 * E),
                ],
                fill="#EAF5FF",
                width=max(1, round(3.5 * E)),
                joint="curve",
            )

            # Guirlande dorée
            guirlande = [
                (
                    x - demi * 0.58 + demi * 1.16 * (j / 8),
                    haut_n + h_etage * (0.55 + 0.18 * math.sin(j / 8 * math.pi)),
                )
                for j in range(9)
            ]
            d.line(guirlande, fill="#F6CE62", width=max(1, round(1.8 * E)), joint="curve")

            # Boules de Noël + reflets
            couleurs_boules = ("#4FA8FF", "#F2C14E", "#E8354B")
            for j, coul in ((2, "#E8354B"), (6, couleurs_boules[n])):
                bx, by = guirlande[j]
                rb = ht * 0.03
                d.ellipse([bx - rb, by - rb, bx + rb, by + rb], fill=coul)
                d.ellipse(
                    [bx - rb * 0.55, by - rb * 0.55, bx - rb * 0.1, by - rb * 0.1],
                    fill="white",
                )

            # Points lumineux
            for _ in range(1 + n):
                lumieres.append((
                    (x + hasard.uniform(-0.55, 0.55) * demi) / k,
                    (haut_n + hasard.uniform(0.35, 0.85) * h_etage) / k,
                ))

        # 4. Étoile au sommet
        r = ht * 0.065
        pts = []
        for i in range(10):
            ang = math.radians(-90 + 36 * i)
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((x + rr * math.cos(ang), base - ht + rr * math.sin(ang)))
        d.polygon(pts, fill=OR)

    # ---------- village de Noël ----------
    lueur = Image.new("L", (W, H), 0)
    dl = ImageDraw.Draw(lueur)
    fenetres = []

    def maison(x, base, l, ht, mur, toit, clocher=False):
        if clocher:
            tx = x - l*.5
            d.rectangle([tx-l*.2, base-ht*1.7, tx+l*.2, base], fill=mur)
            d.polygon([(tx-l*.28, base-ht*1.65), (tx, base-ht*2.55),
                       (tx+l*.28, base-ht*1.65)], fill=toit)
            d.line([(tx-l*.28, base-ht*1.65), (tx, base-ht*2.55),
                    (tx+l*.28, base-ht*1.65)], fill="#F4FAFF", width=round(4*E))
            d.line([(tx, base-ht*2.55), (tx, base-ht*2.85)], fill=OR, width=round(2*E))
            d.line([(tx-ht*.09, base-ht*2.74), (tx+ht*.09, base-ht*2.74)],
                   fill=OR, width=round(2*E))
            fenetres.append((tx-l*.08, base-ht*1.45, tx+l*.08, base-ht*1.12))
        else:                                   # cheminée et fumée
            cx = x + l*.22
            d.rectangle([cx, base-ht*1.45, cx+l*.14, base-ht], fill="#7A3B35")
            d.rectangle([cx-2*E, base-ht*1.5, cx+l*.14+2*E, base-ht*1.42], fill="white")
            for k_, r_ in enumerate((5, 7, 9)):
                fx, fy = cx+l*.07+k_*6*E, base-ht*1.62-k_*13*E
                d.ellipse([fx-r_*E, fy-r_*E, fx+r_*E, fy+r_*E],
                          fill=("#B7B4DA", "#9D99C8", "#8784B8")[k_])
        d.rectangle([x-l/2, base-ht, x+l/2, base], fill=mur)
        faite = (x, base-ht*1.65)
        g, dr = (x-l*.62, base-ht*.95), (x+l*.62, base-ht*.95)
        d.polygon([g, faite, dr], fill=toit)
        d.line([g, faite, dr], fill="#F4FAFF", width=round(8*E), joint="curve")
        d.rectangle([x-l*.09, base-ht*.45, x+l*.09, base], fill="#5A321F")
        d.ellipse([x-l*.07, base-ht*.62, x+l*.07, base-ht*.48], outline="#2E8B57",
                  width=round(3*E))              # couronne sur la porte
        for cote in (-.30, .30):
            fenetres.append((x+l*cote-l*.11, base-ht*.72,
                             x+l*cote+l*.11, base-ht*.40))
        fenetres.append((x-l*.08, base-ht*1.30, x+l*.08, base-ht*1.08))

    couleurs = [("#B8434E", "#5B2A44"), ("#D9A15B", "#6E3340"),
                ("#4F7FA8", "#28365E"), ("#5E8C6A", "#4A2C3A")]

    def hameau(debut, fin, eglise, premier):
        largeur = fin - debut
        k_ = min(1.15, largeur/(330*E))
        if k_ < .35:
            return
        milieu = (debut+fin)/2
        base = sol + 30*E
        places = [(-105, 68, 48, 4), (100, 62, 44, 10), (0, 86, 62, -4)]
        for n, (dx, l, ht, dy) in enumerate(places):
            mur, toit = couleurs[(premier+n) % 4]
            maison(milieu+dx*E*k_, base+dy*E, l*E*k_, ht*E*k_, mur, toit,
                   clocher=(eglise and n == 2))

    for n, (z0, z1) in enumerate(zones):
        hameau(z0*k, z1*k, eglise=(n == 1), premier=n*2)

    for x1, y1, x2, y2 in fenetres:
        marge = (x2-x1)*.7
        dl.ellipse([x1-marge, y1-marge, x2+marge, y2+marge], fill=120)
    lueur = lueur.filter(ImageFilter.GaussianBlur(7*E))
    im.paste(Image.new("RGB", (W, H), "#FFC45C"), (0, 0), lueur)
    d = ImageDraw.Draw(im)
    for x1, y1, x2, y2 in fenetres:
        d.rectangle([x1, y1, x2, y2], fill="#FFE08A")
        cx, cy = (x1+x2)/2, (y1+y2)/2
        d.line([(cx, y1), (cx, y2)], fill="#8A5A2B", width=max(1, round(1.5*E)))
        d.line([(x1, cy), (x2, cy)], fill="#8A5A2B", width=max(1, round(1.5*E)))

    # ---------- sapins placés dans les espaces libres ----------
    colline(H-66*E, 7*E, 4.0, 2.2, "#D5E7FA")

    (g0, g1), (d0, d1) = [(a_*k, b_*k) for a_, b_ in zones]
    for x, ht in ((g0+38*E, 150), (g1-18*E, 92),
                  (d0+22*E, 78), (d1-30*E, 135)):
        sapin(x, H-46*E, ht*E)

    colline(H-50*E, 6*E, 4.0, 2.2, "#E8F3FD")
    colline(H-24*E, 5*E, 5.0, 0.0, "#F9FCFF")

    return im.resize((w, h), Image.LANCZOS), lumieres

def etoile_filante(progression, echelle=1.0):
    """Dessine une étoile filante sur sa traînée (progression entre 0.0 et 1.0)."""
    t = max(0.0, min(1.0, progression))
    longueur_base = 82.0
    hauteur_base = 28.0
    p = Pinceau(longueur_base + 18.0, hauteur_base + 18.0, echelle)

    # Apparition puis disparition douce
    enveloppe = math.sin(t * math.pi)
    longueur = longueur_base * (0.35 + 0.65 * enveloppe)
    dx = longueur
    dy = longueur * (4.0 / 13.0)

    x0, y0 = 10.0, hauteur_base + 8.0
    x1, y1 = x0 + dx, y0 - dy

    p.trait([(x0, y0), (x1, y1)], "#BFD0FF", 3.2 * enveloppe + 0.8)
    p.trait([(x0 + dx * 0.45, y0 - dy * 0.45), (x1, y1)], "#FFF6C8", 1.8 * enveloppe + 0.5)
    p.boule(x1, y1, 4.2 * enveloppe + 1.0, "#FFFDF2")
    return p.finir(contour=False)
