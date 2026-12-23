"""Dessin de la roue de Noël (repris de la branche « interface noël »)."""

import math

from PIL import Image, ImageDraw, ImageFont

ROUGE, SAPIN, OR, PARCHEMIN = "#B3122E", "#146B3A", "#F2C14E", "#F3E2B8"
NEIGE, ENCRE = "#F7FBFF", "#3A2310"
AMPOULES = ["#FF4D4D", "#FFE066", "#5CE1E6", "#7CFF6B"]
TAILLE, C, R = 1860, 930, 840


def police(taille):
    for nom in ("georgiab.ttf", "DejaVuSerif-Bold.ttf"):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def rond(d, x, y, r, **style):
    d.ellipse((x-r, y-r, x+r, y+r), **style)


def disque(cases):
    """La partie qui tourne : les quartiers et leurs textes."""
    n = len(cases)
    angle = 360 / n
    couleurs = [[ROUGE, PARCHEMIN, SAPIN, OR][i % 4] for i in range(n)]
    if n > 1 and couleurs[-1] == ROUGE:
        couleurs[-1] = SAPIN

    image = Image.new("RGBA", (TAILLE, TAILLE))
    d = ImageDraw.Draw(image)
    for i, couleur in enumerate(couleurs):
        d.pieslice((C-R, C-R, C+R, C+R), -(i+1)*angle, -i*angle,
                   fill=couleur, outline=OR, width=6)

    for i, couleur in enumerate(couleurs):
        libelle = str(cases[i]).replace(" ou ", " ou\n")
        if "\n" not in libelle and len(libelle) > 9:
            libelle = libelle.replace(" ", "\n")
        milieu = (i + 0.5) * angle
        calque = Image.new("RGBA", (640, 220))
        ImageDraw.Draw(calque).multiline_text(
            (320, 110), libelle, font=police(54), anchor="mm", align="center",
            fill=NEIGE if couleur in (ROUGE, SAPIN) else ENCRE)
        calque = calque.rotate(milieu, Image.BICUBIC, expand=True)
        x = C + R*0.66*math.cos(math.radians(milieu))
        y = C - R*0.66*math.sin(math.radians(milieu))
        image.alpha_composite(calque, (round(x-calque.width/2), round(y-calque.height/2)))
    return image


def couronne(phase):
    """La partie fixe : bord lumineux, moyeu et pointeur."""
    image = Image.new("RGBA", (TAILLE, TAILLE))
    d = ImageDraw.Draw(image)
    rond(d, C, C, R+72, outline=OR, width=14)
    rond(d, C, C, R+60, outline="#7A0C20", width=60)
    rond(d, C, C, R+3, outline=OR, width=10)
    for i in range(24):
        a = math.radians(i * 15)
        x, y = C + (R+33)*math.cos(a), C - (R+33)*math.sin(a)
        rond(d, x, y, 20, fill=AMPOULES[(i+phase) % 4])
        rond(d, x-6, y-6, 6, fill="white")
    rond(d, C, C, 105, fill=ROUGE, outline=OR, width=16)
    points = []
    for k in range(10):
        a = math.radians(-90 + 36*k)
        r = 70 if k % 2 == 0 else 31
        points.append((C + r*math.cos(a), C + r*math.sin(a)))
    d.polygon(points, fill=OR)
    d.polygon([(C-70, 8), (C+70, 8), (C, 170)], fill=OR, outline=ENCRE, width=6)
    return image
