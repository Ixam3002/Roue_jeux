"""Dessin de la roue de Noël : disque (quartiers et textes) et couronne de sapin."""

from __future__ import annotations

import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from roue_noel.chemins import RACINE

ROUGE, SAPIN, OR, CREME = "#C4152E", "#14703F", "#F2C14E", "#FFF3DC"
NEIGE, ENCRE = "#F7FBFF", "#5A1020"
TAILLE, C, R = 1860, 930, 840
POLICE = str(RACINE / "roue_noel" / "polices" / "Fredoka.ttf")

@lru_cache(maxsize=None)
def police(taille: int, largeur: int = 100) -> ImageFont.FreeTypeFont:
    """Police ronde et grasse, lisible de loin ; `largeur` resserre les lettres (75 à 125)."""
    fonte = ImageFont.truetype(POLICE, taille)
    fonte.set_variation_by_axes([700, largeur])
    return fonte


def _point(rayon: float, angle: float) -> tuple[float, float]:
    a = math.radians(angle)
    return C + rayon * math.cos(a), C - rayon * math.sin(a)


def _boule(d, x, y, r, couleur, **style):
    d.ellipse((x-r, y-r, x+r, y+r), fill=couleur, **style)


def _couper(libelle: str) -> str:
    """Deux lignes pour les libellés longs."""
    libelle = libelle.replace(" ou ", " ou\n")
    return libelle.replace(" ", "\n") if "\n" not in libelle and len(libelle) > 9 else libelle


def disque(cases: list[str]) -> Image.Image:
    """La partie qui tourne : quartiers unis, séparés par des sucres d'orge, et leurs textes."""
    n = len(cases)
    angle = 360 / max(1, n)
    couleurs = [(ROUGE, CREME, SAPIN, OR)[i % 4] for i in range(n)]
    if n > 1 and couleurs[-1] == ROUGE:
        couleurs[-1] = SAPIN
    image = Image.new("RGBA", (TAILLE, TAILLE))
    d = ImageDraw.Draw(image)
    cadre = (C-R, C-R, C+R, C+R)
    for i, couleur in enumerate(couleurs):
        d.pieslice(cadre, -(i+1)*angle, -i*angle, fill=couleur)

    # séparations en sucre d'orge
    for i in range(n):
        for k in range(26):
            d.line((*_point(100 + k*29, i*angle), *_point(130 + k*29, i*angle)),
                   fill="#E0182F" if k % 2 else "#FFFFFF", width=13)

    epaisseur = 2 * math.pi * R * 0.5 / max(1, n) * 0.72        # largeur d'un quartier là où est le texte
    for i, (case, couleur) in enumerate(zip(cases, couleurs)):
        milieu = (i + 0.5) * angle
        libelle = _couper(str(case))
        nombre = libelle.isdigit()
        calque = Image.new("RGBA", (700, 300))
        dc = ImageDraw.Draw(calque)
        etroit = 100 if nombre else 88
        taille = 160 if nombre else 142                         # le plus grand possible dans le quartier
        while taille > 50:
            zone = dc.multiline_textbbox((350, 150), libelle, font=police(taille, etroit), anchor="mm",
                                         align="center", spacing=2)
            haut = epaisseur * (1.2 if "\n" in libelle else 1)
            if zone[2] - zone[0] <= 560 and zone[3] - zone[1] <= haut:
                break
            taille -= 4
        fonce = couleur in (ROUGE, SAPIN)
        dc.multiline_text((350, 150), libelle, font=police(taille, etroit), anchor="mm", align="center",
                          spacing=2, fill=NEIGE if fonce else ENCRE, stroke_width=5 if fonce else 0,
                          stroke_fill="#4B0613" if couleur == ROUGE else "#06331C")
        calque = calque.rotate(milieu, Image.BICUBIC, expand=True)
        x, y = _point(R * 0.61, milieu)
        image.alpha_composite(calque, (round(x - calque.width/2), round(y - calque.height/2)))
    return image


@lru_cache(maxsize=1)
def couronne() -> Image.Image:
    """Le tour fixe : couronne de sapin, houx, pommes de pin, boules et nœud rouge."""
    alea = random.Random(24)
    image = Image.new("RGBA", (TAILLE, TAILLE))
    d = ImageDraw.Draw(image)
    d.ellipse((12, 12, TAILLE-12, TAILLE-12), outline="#0B3D24", width=92)
    for passe, (teintes, longueur) in enumerate(((("#0D4A2B", "#115C36"), 62), (("#187544", "#1E8A50"), 52),
                                                 (("#2BA566", "#1E8A50", "#46BC7E"), 38))):
        for i in range(900):
            a = i * 0.4 + alea.uniform(-.3, .3)
            r = 872 + alea.uniform(-36, 36)
            x, y = _point(r, a)
            rebours = 180 if passe == 1 and i % 3 == 0 else 0
            b = math.radians(a + 90 + alea.uniform(-62, 62) + rebours)
            l = longueur * alea.uniform(.6, 1)
            d.line((x, y, x + l*math.cos(b), y - l*math.sin(b)), fill=alea.choice(teintes), width=7)
    # neige posée sur les aiguilles
    for _ in range(150):
        x, y = _point(872 + alea.uniform(-34, 40), alea.uniform(0, 360))
        _boule(d, x, y, alea.uniform(3, 9), (255, 255, 255, 235))
    decors = ("houx", "rouge", "pin", "or", "houx", "vert", "pin", "rouge", "or")
    for k in range(27):
        a = 90 + (k + 0.5) * 360 / 27
        x, y = _point(874, a)
        genre = decors[k % 9]
        if genre == "houx":
            for s in (-1, 1):
                feuille = Image.new("RGBA", (120, 60))
                f = ImageDraw.Draw(feuille)
                bord = [(4, 30), (24, 12), (38, 18), (56, 4), (74, 16), (94, 8), (116, 30), (94, 52),
                        (74, 44), (56, 56), (38, 42), (24, 48)]
                f.polygon(bord, fill="#35B26E", outline="#0B3D24", width=4)
                f.line((14, 30, 104, 30), fill="#0B3D24", width=3)
                feuille = feuille.rotate(a + 90 + s*32, Image.BICUBIC, expand=True)
                fx, fy = _point(874, a + s*2.9)
                image.alpha_composite(feuille, (round(fx-feuille.width/2), round(fy-feuille.height/2)))
            for dx, dy in ((-13, 6), (13, 6), (0, -14)):
                _boule(d, x+dx, y+dy, 15, "#E0182F", outline="#6B0716", width=3)
                _boule(d, x+dx-4, y+dy-5, 4, "#FFC2C9")
        elif genre == "pin":
            for t in range(5):
                l = 30 - t * 4
                for s in range(-2, 3):
                    _boule(d, x + s*l*.45, y - 26 + t*13, 11 - abs(s), ("#6B4226", "#8A5A35")[(s+t) % 2])
        else:
            couleur = {"rouge": "#E0182F", "or": "#F2C14E", "vert": "#2FB8C6"}[genre]
            _boule(d, x, y, 33, couleur, outline="#00000055", width=3)
            _boule(d, x-10, y-11, 9, "#FFFFFF")
    # gros nœud rouge, en bas
    x, y = C, C + 868
    for s in (-1, 1):
        d.polygon([(x+s*10, y), (x+s*70, y+52), (x+s*104, y+22)], fill="#A50F26")
        d.polygon([(x, y), (x+s*128, y-62), (x+s*150, y), (x+s*128, y+38)], fill="#E0182F",
                  outline="#6B0716", width=5)
        d.polygon([(x+s*40, y-4), (x+s*112, y-34), (x+s*112, y+14)], fill="#A50F26")
    d.rounded_rectangle((x-32, y-34, x+32, y+30), 16, fill="#F0344A", outline="#6B0716", width=5)

    ombre = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ombre.putalpha(image.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * 0.55))
    fond = Image.new("RGBA", image.size)
    fond.alpha_composite(ombre, (0, 10))
    fond.alpha_composite(image)
    return fond
