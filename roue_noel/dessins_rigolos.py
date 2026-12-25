"""Personnages farfelus du décor : luge, ski, soucoupe, baleine volante…

Même principe que dessins.py : chaque fonction dessine l'image d'animation `phase` (0 à 1).
Tout le monde regarde (et avance) vers la droite.
"""

import math

from PIL import Image

from roue_noel.dessins import BLANC, NOIR, OR, ROUGE, ROUGE_FONCE, SAPIN, Pinceau, _renne, traineau

PEAU, VERT, VERT_FONCE, BOIS = "#F6C9A8", "#1F8A4C", "#12613A", "#C98F4E"
CYAN, ORANGE = "#5CE1E6", "#F28C28"
TOUR = 2 * math.pi


def _yeux(p, points, phase, r=3.6):
    """Deux yeux qui clignent."""
    for x, y in points:
        if 0.6 < phase < 0.7:
            p.trait([(x-r, y), (x+r, y)], NOIR, 2.4)
        else:
            p.ovale(x-r, y-r*1.3, x+r, y+r*1.3, NOIR)
            p.boule(x+r*.35, y-r*.45, r*.38, BLANC)


def _cadeau(p, x, y, c, couleur, ruban):
    p.bloc(x-c, y-c, x+c, y+c, 3, couleur)
    p.trait([(x, y-c+2), (x, y+c-2)], ruban, c*.45)
    p.trait([(x-c+2, y), (x+c-2, y)], ruban, c*.45)
    p.boule(x-c*.4, y-c-2, c*.38, ruban)
    p.boule(x+c*.4, y-c-2, c*.38, ruban)


def _bonnet(p, x, y, l, flotte=0.0, couleur=ROUGE):
    """Bonnet posé sur une tête : (x, y) = milieu du bord, l = demi-largeur, pompon vers la gauche."""
    p.forme([(x-l*.9, y), (x-l*.55, y-l*.95), (x+l*.15, y-l*1.2), (x+l*.9, y)], couleur)
    p.trait([(x-l*.1, y-l*1.02), (x-l*1.1, y-l*.8+flotte)], couleur, l*.42)
    p.boule(x-l*1.25, y-l*.72+flotte, l*.3, BLANC)
    p.bloc(x-l, y-l*.2, x+l, y+l*.22, l*.2, BLANC)


def _tete_lutin(p, x, y, r, phase, flotte=0.0):
    for sens in (-1, 1):
        p.forme([(x+sens*r*.85, y-r*.3), (x+sens*r*1.65, y-r*.65), (x+sens*r*.85, y+r*.3)], PEAU)
    p.boule(x, y, r, PEAU)
    _yeux(p, [(x-r*.35, y), (x+r*.4, y)], phase, r*.14)
    p.boule(x-r*.62, y+r*.36, r*.17, "#FF9C9C")
    p.boule(x+r*.68, y+r*.36, r*.17, "#FF9C9C")
    p.trait([(x-r*.3, y+r*.45), (x+r*.03, y+r*.62), (x+r*.38, y+r*.45)], "#8A3B2E", r*.1)
    _bonnet(p, x, y-r*.5, r, flotte, VERT)


def luge_pingouin(phase, echelle):
    a = phase * TOUR
    p = Pinceau(210, 150, echelle)
    y = abs(math.sin(a)) * -4
    for i in range(6):                                              # neige soulevée
        t = (i/6 + phase) % 1
        p.boule(34-t*30, 132-math.sin(t*math.pi)*(16+i*3), 6*(1-t)+1, BLANC)
    v = math.sin(a*2) * 6                                           # écharpe au vent
    p.forme([(92, 74+y), (48, 66+y+v), (22, 74+y-v), (26, 86+y-v), (54, 80+y+v), (92, 88+y)], ROUGE_FONCE)
    p.ovale(66, 34+y, 134, 120+y, "#2B3D5C")                        # corps
    p.ovale(86, 62+y, 134, 118+y, BLANC)
    p.boule(108, 46+y, 27, "#2B3D5C")                               # tête
    p.ovale(98, 30+y, 134, 64+y, BLANC)
    p.forme([(130, 46+y), (154, 53+y), (130, 60+y)], "#F7A823")
    p.trait([(84, 40+y), (134, 40+y)], NOIR, 5)                     # masque de ski
    p.bloc(106, 32+y, 137, 50+y, 8, "#FF7A18")
    p.bloc(110, 35+y, 122, 40+y, 2, "#FFD9A8")
    p.bloc(80, 72+y, 126, 85+y, 6, ROUGE)
    bras = math.sin(a*2) * 10                                       # ailes en l'air
    p.trait([(84, 82+y), (60, 52+y+bras)], "#24344F", 13)
    p.trait([(120, 86+y), (150, 62+y-bras)], "#24344F", 13)
    p.ovale(120, 104+y, 156, 120+y, "#F7A823")                      # pattes en avant
    _bonnet(p, 106, 31+y, 19, v*.6)
    p.bloc(44, 114+y, 172, 126+y, 5, BOIS)                          # luge
    for x in (66, 104, 142):
        p.trait([(x, 124+y), (x, 138+y)], "#8A5A2B", 6)
    p.trait([(36, 140+y), (176, 140+y), (194, 130+y), (196, 112+y), (186, 108+y)], ROUGE, 7)
    return p.finir()


def ski_pere_noel(phase, echelle):
    a = phase * TOUR
    p = Pinceau(230, 200, echelle)
    y = math.sin(a) * 4
    for i in range(7):
        t = (i/7 + phase) % 1
        p.boule(40-t*34, 178-math.sin(t*math.pi)*(12+i*4), 7*(1-t)+1, BLANC)
    p.trait([(112, 106+y), (70, 150+y)], "#9AA7BD", 4)              # bâton du fond
    p.trait([(104, 128+y), (128, 146+y), (112, 170)], "#A50F26", 19)
    p.trait([(96, 126+y), (134, 142+y), (118, 170)], ROUGE, 20)     # jambes fléchies
    p.bloc(100, 158, 140, 178, 7, NOIR)
    p.ovale(66, 62+y, 136, 138+y, ROUGE)                            # manteau
    p.trait([(72, 118+y), (128, 126+y)], NOIR, 9)
    p.bloc(96, 116+y, 110, 131+y, 3, OR)
    v = math.sin(a*2) * 6                                           # barbe et bonnet au vent
    p.boule(134, 54+y, 24, PEAU)
    p.forme([(120, 58+y), (108, 80+y+v), (92, 86+y-v), (120, 92+y), (146, 82+y), (156, 64+y)], BLANC)
    p.boule(142, 68+y, 12, BLANC)
    p.ovale(134, 56+y, 162, 68+y, BLANC)
    p.boule(157, 53+y, 6, "#F08C84")
    p.trait([(112, 45+y), (156, 47+y)], NOIR, 5)
    p.bloc(136, 37+y, 162, 54+y, 7, "#2FB8C6")                      # masque
    p.bloc(140, 40+y, 150, 45+y, 2, "#C8F6FA")
    _bonnet(p, 132, 35+y, 25, v)
    p.trait([(104, 84+y), (134, 104+y), (164, 96+y)], "#DD2A42", 17)  # bras
    p.boule(166, 95+y, 9, SAPIN)
    p.trait([(170, 88+y), (112, 152+y)], "#C5CEDD", 4)              # bâton de devant
    p.boule(114, 150+y, 6, NOIR)
    p.trait([(34, 182), (196, 182), (214, 174), (220, 162)], OR, 7)   # skis
    return p.finir()


def lutin_jongleur(phase, echelle):
    a = phase * TOUR
    p = Pinceau(190, 250, echelle)
    pli = abs(math.sin(a*1.5)) * 4
    couleurs = ((ROUGE, OR), ("#2F6FD0", BLANC), ("#7E45C4", OR), ("#EE7A14", BLANC))
    for i, (c, r) in enumerate(couleurs):
        b = a + i * TOUR / 4
        _cadeau(p, 95+66*math.cos(b), 74-52*math.sin(b), 12, c, r)
    for x, s in ((80, -1), (110, 1)):
        p.trait([(x, 200), (x+s*4, 216+pli), (x, 232)], ROUGE, 12)
        p.ovale(x-13+s*6, 226, x+15+s*6, 242, VERT_FONCE)
        p.boule(x+s*20, 229, 5, OR)
    b1, b2 = math.sin(a*2)*10, math.cos(a*2)*10
    p.trait([(72, 162+pli), (44, 158+b1), (34, 132+b1)], VERT, 12)
    p.trait([(118, 162+pli), (146, 158+b2), (156, 132+b2)], VERT, 12)
    p.boule(34, 128+b1, 8, PEAU)
    p.boule(156, 128+b2, 8, PEAU)
    p.bloc(66, 146+pli, 124, 206, 16, VERT)
    p.bloc(66, 182+pli/2, 124, 192+pli/2, 2, NOIR)
    p.bloc(88, 179+pli/2, 102, 195+pli/2, 2, OR)
    _tete_lutin(p, 95, 124+pli, 27, phase, math.sin(a*2)*4)
    return p.finir()


def lutin_ballon(phase, echelle):
    """Un lutin s'envole, accroché à un sucre d'orge gonflé à l'hélium."""
    a = phase * TOUR
    p = Pinceau(170, 300, echelle)
    dx = math.sin(a) * 7
    p.trait([(85, 112), (85+dx*.4, 150), (84+dx, 186)], "#E8EEF9", 2.5)
    p.boule(85, 62, 54, BLANC)
    for i in range(6):                                              # spirale rouge
        b = a*.5 + i * TOUR / 6
        points = [(85+r*math.cos(b+r*.022), 62+r*math.sin(b+r*.022)) for r in range(3, 52, 6)]
        p.trait(points, ROUGE, 10)
    p.boule(85, 62, 9, BLANC)
    p.ovale(56, 24, 76, 40, "#FFE9EC")
    p.forme([(76, 122), (85, 110), (94, 122)], ROUGE)
    x = 85 + dx
    for s in (-1, 1):
        balance = math.sin(a*2 + s) * 9
        p.trait([(x+s*9, 262), (x+s*12+balance, 282)], ROUGE, 10)
        p.ovale(x+s*12+balance-11, 278, x+s*12+balance+12, 292, VERT_FONCE)
    p.bloc(x-22, 226, x+22, 268, 13, VERT)
    p.bloc(x-22, 250, x+22, 257, 2, NOIR)
    p.trait([(x-16, 234), (x-32, 256+math.sin(a*2)*6)], VERT, 10)
    p.trait([(x+14, 234), (x+20, 206), (x, 186)], VERT, 10)
    p.boule(x-1, 185, 7, PEAU)
    _tete_lutin(p, x-3, 214, 20, phase, math.sin(a)*4)
    return p.finir()


def lutin_coucou(phase, echelle):
    """Buste de lutin qui salue (il sort des cheminées)."""
    a = phase * TOUR
    p = Pinceau(120, 130, echelle)
    s = math.sin(a*2) * 10
    p.bloc(34, 82, 86, 126, 14, VERT)
    p.trait([(80, 94), (102, 76), (100+s, 50)], VERT, 11)
    p.boule(100+s, 46, 8, PEAU)
    _tete_lutin(p, 58, 62, 26, phase, s*.4)
    for x, y, r in ((38, 72, 5), (74, 80, 4), (52, 90, 6)):         # suie
        p.boule(x, y, r, "#5B5F6E")
    return p.finir()


def renne_skate(phase, echelle):
    a = phase * TOUR
    p = Pinceau(230, 170, echelle)
    y = -abs(math.sin(a)) * 5
    for i in range(4):
        t = (i/4 + phase) % 1
        p.trait([(26-t*20, 60+i*22), (46-t*20, 60+i*22)], CYAN, 3)
    _renne(p, 8, 24+y, 0.02 + 0.03*math.sin(a))
    p.trait([(150, 63+y), (190, 63+y)], NOIR, 4)                    # lunettes de star
    p.bloc(155, 56+y, 172, 71+y, 4, NOIR)
    p.bloc(176, 56+y, 191, 70+y, 4, NOIR)
    p.trait([(159, 60+y), (163, 65+y)], BLANC, 2)
    p.trait([(18, 136+y), (30, 144+y), (184, 144+y), (202, 134+y)], "#7E45C4", 11)
    p.trait([(40, 143+y), (176, 143+y)], OR, 3)
    for x in (52, 160):
        p.boule(x, 156+y, 10, "#FF6FA5")
        p.boule(x+5*math.cos(a*2), 156+y+5*math.sin(a*2), 3, BLANC)
    return p.finir()


def sapin_coureur(phase, echelle):
    a = phase * TOUR
    p = Pinceau(170, 230, echelle)
    y = -abs(math.sin(a)) * 9
    for dec, c in ((math.pi, "#5E3A22"), (0, "#7C4A2A")):           # jambes à fond la caisse
        s, leve = math.sin(a+dec), max(0, math.cos(a+dec))
        genou, pied = (85+s*20+8, 192+y), (85+s*34-leve*8, 214-leve*20)
        p.trait([(85, 172+y), genou, pied], c, 11)
        p.bloc(pied[0]-9, pied[1]-6, pied[0]+17, pied[1]+8, 6, ROUGE)
    penche = 9
    for i, (haut, bas, l) in enumerate(((22, 82, 36), (54, 128, 52), (92, 178, 66))):
        dx = penche*(2-i)*.8
        p.forme([(85+dx+4, haut+y), (85+dx+l, bas+y), (85+dx+l*.5, bas-7+y), (85+dx, bas+3+y),
                 (85+dx-l*.5, bas-7+y), (85+dx-l, bas+y)], ("#2FA35C", "#1F8A4C", "#177743")[i])
    boules = ((70, 72), (118, 74), (50, 118), (132, 120), (40, 164), (84, 166), (128, 162))
    for i, (x, yy) in enumerate(boules):
        c = (OR, "#FF4D4D", CYAN, "#FF9AD5")[(i + int(phase*4)) % 4]
        p.boule(x, yy+y, 6, c)
    p.boule(80, 104+y, 14, BLANC)
    p.boule(110, 104+y, 14, BLANC)
    p.boule(85, 106+y, 6, NOIR)
    p.boule(115, 106+y, 6, NOIR)
    p.ovale(84, 124+y, 108, 146+y, "#7A1420")                       # il crie
    p.ovale(89, 137+y, 103, 145+y, "#FF8A8A")
    for x, s in ((36, -1), (140, 1)):
        p.trait([(x, 138+y), (x+s*20, 122+y+math.sin(a*2+s)*14)], "#7C4A2A", 7)
    cx, cy = 104, 28+y                                              # étoile
    p.forme([(cx+(15 if k % 2 == 0 else 6)*math.cos(-math.pi/2+k*math.pi/5),
              cy+(15 if k % 2 == 0 else 6)*math.sin(-math.pi/2+k*math.pi/5)) for k in range(10)], OR)
    return p.finir()


def dinde_parachute(phase, echelle):
    """Une dinde de Noël qui a préféré sauter."""
    a = phase * TOUR
    p = Pinceau(200, 270, echelle)
    dx = math.sin(a) * 6
    for x in (18, 60, 100, 140, 182):
        p.trait([(x, 88), (100+dx, 180)], "#E8EEF9", 2)
    couleurs = (ROUGE, BLANC, SAPIN, BLANC, ROUGE)                  # toile rayée
    p.d.pieslice([8*p.k, 6*p.k, 192*p.k, 176*p.k], 180, 360, fill=ROUGE)
    for i, c in enumerate(couleurs):
        x1, x2 = 8+i*36.8, 8+(i+1)*36.8
        haut = [(x, 91-85*math.sqrt(max(0, 1-((x-100)/92)**2)))
                for x in [x1+(x2-x1)*t/6 for t in range(7)]]
        p.forme([(x1, 91), *haut, (x2, 91)], c)
        p.ovale(x1, 82, x2, 100, c)
    x = 100 + dx
    for i in range(7):                                              # queue en éventail
        b = math.radians(200 + i*23)
        p.trait([(x-8, 206), (x-8+44*math.cos(b), 206+36*math.sin(b))],
                ("#C96A2B", OR, ROUGE)[i % 3], 12)
    p.ovale(x-34, 182, x+32, 240, "#8A5230")
    p.ovale(x-14, 196, x+24, 236, "#B97A4B")
    bat = math.sin(a*2) * 14
    p.forme([(x-26, 200), (x-58, 206+bat), (x-52, 220+bat), (x-20, 220)], "#6E3F22")
    for s in (-12, 10):
        p.trait([(x+s, 236), (x+s+math.sin(a*2+s)*6, 256)], "#F7A823", 5)
    p.trait([(x+20, 200), (x+32, 176)], "#8A5230", 15)
    p.boule(x+34, 172, 14, "#A2673C")
    for s in (0, 1):                                                # yeux exorbités
        p.boule(x+31+s*11, 167, 6.5, BLANC)
        p.boule(x+32+s*11+math.cos(a*2)*2, 167+math.sin(a*2)*2, 2.6, NOIR)
    p.forme([(x+42, 172), (x+60, 178), (x+42, 183)], "#F7A823")
    p.ovale(x+37, 180, x+46, 197, ROUGE)
    _bonnet(p, x+34, 161, 13, bat*.3)
    return p.finir()


def baleine(phase, echelle):
    """Baleine volante en bonnet, avec son jet de flocons."""
    a = phase * TOUR
    p = Pinceau(360, 230, echelle)
    y = math.sin(a) * 5
    q = math.sin(a) * 16
    p.forme([(70, 142+y), (28, 104+y+q), (6, 110+y+q), (22, 132+y+q), (6, 158+y+q), (30, 160+y+q),
             (74, 164+y)], "#3F6FB5")
    p.ovale(48, 80+y, 330, 214+y, "#4F86D1")
    p.d.pieslice([p.k*56, p.k*(92+y), p.k*326, p.k*(212+y)], 8, 172, fill="#DDEBFB")
    for x in (118, 150, 182, 214, 246):
        p.trait([(x, 168+y), (x+4, 196+y)], "#A9C6E8", 3)
    p.trait([(250, 158+y), (280, 170+y), (318, 154+y)], "#27497F", 4)
    _yeux(p, [(270, 132+y)], phase, 8)
    p.boule(252, 152+y, 8, "#FF9CB5")
    n = math.sin(a) * 14
    p.forme([(176, 172+y), (146, 206+y+n), (170, 216+y+n), (212, 180+y)], "#3F6FB5")
    for i in range(12):                                             # jet
        t = (i/12 + phase) % 1
        s = -1 if i % 2 else 1
        p.boule(168+s*t*46, 80+y-math.sin(t*math.pi*.8)*64, 4+3*(1-t), BLANC)
    p.trait([(120, 92+y), (128, 120+y), (122, 160+y)], ROUGE, 8)    # cadeau ficelé sur le dos
    _cadeau(p, 116, 78+y, 20, SAPIN, OR)
    _bonnet(p, 256, 92+y, 40, math.sin(a*2)*6)
    return p.finir()


def ovni(phase, echelle):
    """Des extraterrestres fêtent Noël : ils embarquent un bonhomme de neige."""
    a = phase * TOUR
    p = Pinceau(260, 330, echelle)
    y = math.sin(a) * 4
    monte = math.sin(a) * 10                                        # bonhomme aspiré
    x0 = 130 + math.sin(a) * 5
    for s in (-1, 1):
        p.trait([(x0+s*20, 236+monte), (x0+s*44, 214+monte+math.sin(a*2+s)*10)], "#6B4226", 4)
    p.boule(x0, 262+monte, 30, "#F4F9FF")
    p.boule(x0, 222+monte, 21, BLANC)
    p.boule(x0-7, 218+monte, 3.6, NOIR)
    p.boule(x0+8, 218+monte, 3.6, NOIR)
    p.ovale(x0-5, 228+monte, x0+6, 238+monte, NOIR)
    p.forme([(x0, 222+monte), (x0+20, 226+monte), (x0, 229+monte)], ORANGE)
    p.bloc(x0-20, 190+monte-8, x0+20, 196+monte-6, 2, NOIR)
    p.bloc(x0-13, 166+monte-8, x0+13, 192+monte-6, 3, NOIR)
    p.ovale(70, 16+y, 190, 116+y, "#BFEFF5")                        # coupole
    p.boule(130, 66+y, 27, "#7CD66B")                               # pilote
    for s in (-1, 1):
        p.ovale(130+s*12-8, 56+y, 130+s*12+8, 76+y, NOIR)
        p.boule(130+s*12+3, 61+y, 2.6, BLANC)
    p.trait([(122, 84+y), (130, 87+y), (138, 84+y)], "#2C6B22", 3)
    _bonnet(p, 130, 47+y, 22, math.sin(a*2)*3)
    p.ovale(14, 78+y, 246, 142+y, "#8D9DBB")
    p.ovale(26, 80+y, 234, 122+y, "#B9C6DD")
    for i in range(7):
        c = ("#FF4D4D", OR, CYAN, "#7CFF6B")[(i+int(phase*8)) % 4]
        p.boule(40+i*30, 116+y+10*math.sin(math.pi*i/6), 7, c)
    im = p.finir()
    # rayon translucide par-dessous
    r = Pinceau(260, 330, echelle)
    r.forme([(92, 136), (168, 136), (226, 326), (34, 326)], (150, 255, 190, 95))
    fond = r.finir(contour=False)
    fond.alpha_composite(im)
    return fond


def pointeur(_phase, echelle):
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


def traineau_lutin(phase, echelle):
    """Le traîneau, avec un lutin accroché à l'arrière qui regrette son choix."""
    a = phase * TOUR
    p = Pinceau(580, 210, echelle)
    y = 150 + math.sin(a+.6) * 9
    p.trait([(158, 138+math.sin(a)*3), (118, 146+math.sin(a)*5), (84, y-10)], "#E8D3A0", 4)    # corde
    for s in (-1, 1):                                               # jambes au vent
        b = math.sin(a*2+s) * 9
        p.trait([(38, y+6+s*6), (18, y+10+s*10+b)], ROUGE, 10)
        p.ovale(4, y+4+s*10+b, 25, y+18+s*10+b, VERT_FONCE)
    p.bloc(32, y-10, 72, y+20, 13, VERT)
    p.trait([(64, y-2), (84, y-10)], VERT, 10)
    p.trait([(58, y-4), (80, y-6)], VERT_FONCE, 9)
    p.boule(85, y-10, 7, PEAU)
    _tete_lutin(p, 62, y-24, 20, .3, math.sin(a*2)*6)
    p.ovale(60, y-20, 71, y-7, "#7A1420")                           # « Aaaah ! »
    im = p.finir()
    fond = Image.new("RGBA", im.size)
    fond.alpha_composite(im)
    fond.alpha_composite(traineau(phase, echelle), (round(110*echelle), 0))
    return fond


def lutin_farceur(phase, echelle):
    """Sourire en coin, sourcils froncés, lance-pierre dans la poche : prêt à tout casser."""
    a = phase * TOUR
    p = Pinceau(150, 190, echelle)
    y = abs(math.sin(a*2)) * -5                                     # il pouffe
    for x in (56, 86):
        p.trait([(x, 146), (x, 168)], "#F2C14E", 12)
        p.trait([(x-5, 157), (x+5, 157)], NOIR, 4)
        p.ovale(x-13, 162, x+16, 178, "#4B2A7B")
        p.boule(x+18, 164, 5, OR)
    p.bloc(42, 102+y, 100, 152, 16, "#7E45C4")
    p.bloc(42, 132, 100, 141, 2, NOIR)
    p.trait([(48, 112+y), (26, 128+y), (44, 134+y)], "#7E45C4", 11)
    b = math.sin(a*2) * 8
    p.trait([(94, 112+y), (118, 104+y), (106, 86+y+b*.3)], "#7E45C4", 11)
    p.boule(104, 86+y+b*.3, 7, PEAU)                                # main devant la bouche
    for sens in (-1, 1):
        p.forme([(70+sens*24, 66+y), (70+sens*50, 52+y), (70+sens*24, 82+y)], PEAU)
    p.boule(70, 74+y, 29, PEAU)
    for sens in (-1, 1):                                            # regard en coin
        p.ovale(70+sens*11-7, 64+y, 70+sens*11+7, 79+y, BLANC)
        p.boule(70+sens*11+3.5, 73+y, 3.6, NOIR)
        p.trait([(70+sens*19, 57+y), (70+sens*6, 64+y)], "#5B2F1B", 4)
    p.forme([(56, 85+y), (90, 80+y), (84, 95+y), (68, 97+y)], "#7A1420")
    p.forme([(58, 86+y), (88, 82+y), (86, 87+y), (62, 90+y)], BLANC)
    p.boule(48, 86+y, 5, "#FF9C9C")
    _bonnet(p, 70, 57+y, 29, math.sin(a*2)*5, "#7E45C4")
    return p.finir()


def ours_polaire(phase, echelle):
    """Ours polaire en balade, un bébé pingouin en équilibre sur le dos."""
    a = phase * TOUR
    p = Pinceau(260, 210, echelle)
    y = abs(math.sin(a)) * -4
    fourrure, ombre = "#F7F4EA", "#D9DCE3"
    pattes = ((74, math.pi, ombre), (166, math.pi*1.5, ombre), (58, 0, fourrure), (150, math.pi*.5, fourrure))
    for x, dec, c in pattes:
        s, leve = math.sin(a+dec), max(0, math.cos(a+dec)) * 10
        pied = (x+s*15, 188-leve)
        p.trait([(x, 146+y), pied], c, 30)
        p.ovale(pied[0]-17, pied[1]-3, pied[0]+23, pied[1]+15, c)
    p.boule(26, 116+y, 9, fourrure)
    p.ovale(24, 78+y, 190, 170+y, fourrure)                         # corps
    p.ovale(52, 132+y, 164, 170+y, ombre)
    bx, by = 88 + math.sin(a)*3, 52 + y*1.6                         # pingouin passager
    for s in (-1, 1):
        p.trait([(bx+s*14, by), (bx+s*31, by-10+math.sin(a*2)*8)], "#24344F", 8)
    p.ovale(bx-19, by-24, bx+19, by+30, "#2B3D5C")
    p.ovale(bx-12, by-6, bx+13, by+28, BLANC)
    _yeux(p, [(bx-3, by-10), (bx+9, by-10)], phase, 2.6)
    p.forme([(bx+4, by-6), (bx+20, by-2), (bx+4, by+2)], "#F7A823")
    _bonnet(p, bx, by-20, 14, math.sin(a*2)*3)
    for s in (0, 34):                                               # tête
        p.boule(178+s, 60+y, 10, fourrure)
        p.boule(178+s, 60+y, 5, "#F2B8B0")
    p.ovale(158, 58+y, 226, 122+y, fourrure)
    p.ovale(196, 84+y, 246, 118+y, "#FFFFFF")
    p.ovale(232, 85+y, 250, 98+y, NOIR)
    p.trait([(214, 108+y), (226, 112+y), (238, 106+y)], NOIR, 3)
    _yeux(p, [(200, 80+y), (218, 80+y)], phase, 4)
    v = math.sin(a) * 6                                             # écharpe
    p.forme([(160, 116+y), (128, 126+y+v), (108, 120+y-v), (112, 136+y-v), (132, 142+y+v), (170, 128+y)],
            "#1B6FB5")
    p.trait([(162, 114+y), (182, 128+y), (208, 124+y)], "#2B8FDB", 14)
    return p.finir()


def cadeau_ruban(phase, echelle):
    """Petit cadeau tout simple (débris de l'explosion, listes)."""
    p = Pinceau(60, 60, echelle)
    _cadeau(p, 30, 34, 20, ROUGE, OR)
    return p.finir()


PERSONNAGES = ("luge_pingouin", "ski_pere_noel", "lutin_jongleur", "lutin_ballon", "lutin_coucou",
               "renne_skate", "sapin_coureur", "dinde_parachute", "baleine", "ovni", "pointeur",
               "cadeau_ruban", "traineau_lutin", "lutin_farceur", "ours_polaire")
