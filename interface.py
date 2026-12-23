"""Interface graphique de la roue de la fortune - Edition Noël."""

import ctypes
import math
import random
import tkinter as tk

from PIL import Image, ImageDraw, ImageFont, ImageTk

import dessins
import parchemin as deco
from roue import Roue


# ============================================================
# COULEURS
# ============================================================

NUIT = "#0B2545"
ROUGE = "#B3122E"
SAPIN = "#146B3A"
OR = "#F2C14E"
NEIGE = "#F7FBFF"
ENCRE = "#3A2310"
PARCHEMIN = "#F3E2B8"

AMPOULES = ["#FF4D4D", "#FFE066", "#5CE1E6", "#7CFF6B"]

TITRE = "Georgia"
TEXTE = "Verdana"

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except (AttributeError, OSError):
    pass


# ============================================================
# OUTILS DE DESSIN
# ============================================================

def police(taille):
    for nom in ("georgiab.ttf", "DejaVuSerif-Bold.ttf"):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def rond(d, x, y, r, **style):
    d.ellipse((x-r, y-r, x+r, y+r), **style)


def etoile(d, x, y, r, couleur):
    points = []
    for k in range(10):
        a = math.radians(-90 + 36*k)
        rr = r if k % 2 == 0 else r*0.45
        points.append((x + rr*math.cos(a), y + rr*math.sin(a)))
    d.polygon(points, fill=couleur)


# Image : (dessin, largeur de base du dessin, largeur à l'écran, nb d'images)
SPRITES = {
    "renne": ("renne", 215, 125, 12),
    "petit_renne": ("renne", 215, 88, 12),
    "pingouin": ("pingouin", 130, 64, 12),
    "bebe_pingouin": ("pingouin", 130, 42, 12),
    "lapin": ("lapin", 110, 54, 12),
    "traineau": ("traineau", 470, 270, 12),
    "bonhomme": ("bonhomme", 150, 82, 12),
}

# Qui passe ensemble : [(image, place derrière le premier)], vitesse
PASSAGES = {
    "renne": ([("renne", 0)], 2.4),
    "troupeau": ([("renne", 0), ("petit_renne", 118), ("renne", 215)], 2.4),
    "famille": ([("pingouin", 0), ("bebe_pingouin", 58),
                 ("bebe_pingouin", 102)], 1.3),
    "lapins": ([("lapin", 0), ("lapin", 70)], 2.0),
    "traineau": ([("traineau", 0)], 3.0),
}
PAS_MS = 30
NB_FLOCONS = 110      # à baisser si l'animation saccade


class Animation:
    """Les images d'un personnage, préparées seulement quand on en a besoin."""

    def __init__(self, nom, echelle, nombre):
        self.nom, self.echelle, self.nombre = nom, echelle, nombre
        self.images = [None] * nombre

    def __len__(self):
        return self.nombre

    def __getitem__(self, i):
        if self.images[i] is None:
            self.images[i] = ImageTk.PhotoImage(
                dessins.image(self.nom, i, self.echelle, self.nombre))
        return self.images[i]


# ============================================================
# INTERFACE PRINCIPALE
# ============================================================

class Interface:

    def __init__(self, root, cases_texte, gestion_joueurs, callback_manche):

        self.root = root
        self.cases_texte = cases_texte
        self.gestion_joueurs = gestion_joueurs
        self.callback_manche = callback_manche

        self.nb_cases = len(cases_texte)

        palette = [ROUGE, PARCHEMIN, SAPIN, OR]

        self.colors_cases = [
            palette[i % 4]
            for i in range(self.nb_cases)
        ]

        if self.nb_cases > 1 and self.colors_cases[-1] == ROUGE:
            self.colors_cases[-1] = SAPIN

        self.phase = 0
        self.taille = 0

        self.flocons = []
        self.lumieres = []
        self.taille_decor = None
        self.decor_prevu = None
        self.fond_decor = None
        self.photo = None
        self.centre = (0, 0)
        self.temps = 0

        self.e = root.winfo_fpixels("1i") / 96

        root.tk.call("tk", "scaling", self.e * 96 / 72)

        root.title("La roue de Noël")
        root.geometry(f"{self.px(1150)}x{self.px(760)}")
        root.minsize(self.px(900), self.px(650))
        root.configure(bg=NUIT)

        try:
            root.state("zoomed")
        except tk.TclError:
            pass

        self._preparer_roue()
        self._creer_interface()

        self.roue = Roue(
            root=self.root,
            nombre_cases=self.nb_cases,
            dessiner_roue=self.dessiner_roue,
            actualiser_jauge=self.actualiser_jauge,
            afficher_statut=self.afficher_statut,
            fin_rotation=self.callback_manche,
        )

        self.canvas.bind("<ButtonPress-1>", self._clic_presse)
        self.canvas.bind("<Motion>", self._survol)
        self.canvas.bind("<ButtonRelease-1>", self._clic_relache)

        self.ordre_sol = []
        self.item_bonhomme = None
        self._preparer_persos()

        self._animer_neige()
        self._animer_lumieres()
        self._animer_bonhomme()
        self.root.after(4000, self._etoile_filante)

        self.root.after(1500, self._lancer_au_sol)
        self.root.after(5000, self._lancer_traineau)

    def px(self, valeur):
        return round(valeur * self.e)

    # ========================================================
    # CRÉATION DE L'INTERFACE
    # ========================================================

    def _creer_interface(self):

        # UNE SEULE toile pour toute la fenêtre : un seul décor
        self.canvas = tk.Canvas(self.root, bg=NUIT, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.item_decor = self.canvas.create_image(0, 0, anchor="nw")
        self.item_roue = self.canvas.create_image(
            0, 0, anchor="center", tags="roue"
        )
        self.canvas.bind("<Configure>", self._redimensionner)

        # ce que le parchemin de droite affiche
        self.statut = "En attente du premier lancer."
        self.progres = 0.0

    # ========================================================
    # MISE EN PAGE ET DÉCOR
    # ========================================================

    def _redimensionner(self, event):
        # on attend la fin du redimensionnement avant de redessiner
        if self.decor_prevu:
            self.root.after_cancel(self.decor_prevu)
        self.decor_prevu = self.root.after(
            80, self._composer, event.width, event.height)

    def _composer(self, w, h):

        if w < 100 or h < 100 or (w, h) == self.taille_decor:
            return

        self.taille_decor = (w, h)
        c = self.canvas

        largeur_panneau = self.px(400)
        haut = self.px(130)
        bas = self.px(125)

        # places libres à gauche et à droite de la roue
        zone_l = w - largeur_panneau - 40
        zone_h = h - haut - self.px(95)
        self.taille = max(200, min(zone_l, zone_h) - 4)
        self.centre = (20 + zone_l//2, haut + zone_h//2)
        zones = [(0, self.centre[0] - self.taille//2),
                 (self.centre[0] + self.taille//2, w - largeur_panneau - 20)]

        self.fond_decor, points = dessins.paysage(w, h, self.e, zones)
        self._encadrer(self.fond_decor)
        self.photo_decor = ImageTk.PhotoImage(self.fond_decor)
        c.itemconfig(self.item_decor, image=self.photo_decor)

        # Roue
        dim = (self.taille, self.taille)
        self.disque = self.disque_grand.resize(dim, Image.LANCZOS, reducing_gap=2.0)
        self.couronnes = [
            im.resize(dim, Image.LANCZOS, reducing_gap=2.0)
            for im in self.couronnes_grandes
        ]

        # le fond de la roue = le morceau de décor situé derrière elle
        x0 = self.centre[0] - self.taille//2
        y0 = self.centre[1] - self.taille//2
        self.fond = self.fond_decor.crop(
            (x0, y0, x0+self.taille, y0+self.taille))

        self.photo = ImageTk.PhotoImage(self.fond)
        c.itemconfig(self.item_roue, image=self.photo)
        c.coords(self.item_roue, *self.centre)
        self.dessiner_roue()

        self._dessiner_guirlande_et_titre(w)
        self._creer_lumieres_sapins(points)
        self._placer_bonhomme(zones[0], h)
        self._creer_neige(w, h)
        self._dessiner_panneau()
        self._ordonner()

    def _ordonner(self):
        for tag in ("filante", "sapin", "bonhomme", "roue", "guirlande", "perso", "titre", "flocon", "panneau"):
            if self.canvas.find_withtag(tag):
                self.canvas.tag_raise(tag)

    def _dessiner_guirlande_et_titre(self, largeur_px):

        c = self.canvas
        e = self.e
        c.delete("guirlande", "titre")
        largeur = largeur_px / e

        points = []
        for x in range(0, int(largeur)+10, 5):
            points.extend([x*e, (5 + 13*abs(math.sin(x*math.pi/160)))*e])

        c.create_line(*points, fill=SAPIN, width=4*e, tags="guirlande")

        for i, x in enumerate(range(40, int(largeur), 80)):
            c.create_rectangle(
                (x-3)*e, 14*e, (x+3)*e, 20*e,
                fill="#8A95A8", outline="", tags="guirlande")
            c.create_oval(
                (x-6)*e, 18*e, (x+6)*e, 35*e,
                fill=AMPOULES[i % 4], outline="",
                tags=("guirlande", "lampe"))

        for dx, dy, couleur in ((3, 3, ROUGE), (0, 0, NEIGE)):
            c.create_text(
                largeur_px/2+dx*e, (78+dy)*e,
                text="La roue de Noël", fill=couleur,
                font=(TITRE, -self.px(40), "bold"), tags="titre")

    def _encadrer(self, image):
        """Le même cadre rouge et or que la fenêtre des joueurs."""
        d = ImageDraw.Draw(image)
        w, h = image.size
        for marge, couleur, epaisseur in ((0, ROUGE, 8), (8, OR, 3)):
            m = self.px(marge)
            d.rectangle([m, m, w-1-m, h-1-m], outline=couleur,
                        width=self.px(epaisseur))

    def _creer_lumieres_sapins(self, points):
        c = self.canvas
        c.delete("sapin")
        r = 2.6*self.e
        self.lumieres = [
            c.create_oval(x-r, y-r, x+r, y+r, outline="",
                          fill=random.choice(AMPOULES), tags="sapin")
            for x, y in points
        ]

    # ========================================================
    # NEIGE
    # ========================================================

    def _creer_neige(self, w, h):
        c = self.canvas
        c.delete("flocon")
        self.flocons = []

        for _ in range(NB_FLOCONS):
            t = random.choice([2, 2, 3, 3, 4, 5]) * self.e
            x, y = random.uniform(0, w), random.uniform(0, h)
            item = c.create_oval(
                x, y, x+t, y+t,
                fill=NEIGE, outline="", tags="flocon")
            # [item, x, y, taille, vitesse, décalage du balancement]
            self.flocons.append(
                [item, x, y, t, t*0.32, random.uniform(0, 6.3)])

    def _animer_neige(self):

        if not self.root.winfo_exists():
            return

        self.temps += 1

        if self.taille_decor:
            w, h = self.taille_decor

            for f in self.flocons:
                item, x, y, t, vitesse, decal = f
                y += vitesse
                if y > h:           # le flocon repart du haut, bien rond
                    y = -t
                    x = random.uniform(0, w)
                    f[1] = x
                f[2] = y
                xx = x + math.sin(self.temps/25 + decal) * 8*self.e
                self.canvas.coords(item, xx, y, xx+t, y+t)

        self.root.after(40, self._animer_neige)

    # ========================================================
    # PRÉPARATION DE LA ROUE
    # ========================================================

    def _preparer_roue(self):

        c, r = 930, 840
        angle = 360/self.nb_cases

        disque = Image.new("RGBA", (1860, 1860))
        d = ImageDraw.Draw(disque)

        for i, couleur in enumerate(self.colors_cases):

            d.pieslice(
                (c-r, c-r, c+r, c+r),
                -(i+1)*angle,
                -i*angle,
                fill=couleur,
                outline=OR,
                width=6
            )

        for i, couleur in enumerate(self.colors_cases):

            texte = str(self.cases_texte[i]).replace(" ou ", " ou\n")
            milieu = (i+0.5)*angle

            calque = Image.new("RGBA", (640, 200))

            ImageDraw.Draw(calque).multiline_text(
                (320, 100),
                texte,
                font=police(54),
                anchor="mm",
                align="center",
                fill=NEIGE if couleur in (ROUGE, SAPIN) else ENCRE
            )

            calque = calque.rotate(
                milieu,
                Image.BICUBIC,
                expand=True
            )

            x = c+r*0.66*math.cos(math.radians(milieu))
            y = c-r*0.66*math.sin(math.radians(milieu))

            disque.alpha_composite(
                calque,
                (
                    round(x-calque.width/2),
                    round(y-calque.height/2)
                )
            )

        self.disque_grand = disque
        self.couronnes_grandes = []

        for phase in range(4):

            image = Image.new("RGBA", (1860, 1860))
            d = ImageDraw.Draw(image)

            rond(d, c, c, r+72, outline=OR, width=14)
            rond(d, c, c, r+60, outline="#7A0C20", width=60)
            rond(d, c, c, r+3, outline=OR, width=10)

            for i in range(24):

                a = math.radians(i*15)

                x = c+(r+33)*math.cos(a)
                y = c-(r+33)*math.sin(a)

                rond(
                    d, x, y, 20,
                    fill=AMPOULES[(i+phase) % 4]
                )

                rond(
                    d, x-6, y-6, 6,
                    fill="white"
                )

            rond(
                d, c, c, 105,
                fill=ROUGE,
                outline=OR,
                width=16
            )

            etoile(d, c, c, 70, OR)

            d.polygon(
                [(c-70, 8), (c+70, 8), (c, 170)],
                fill=OR,
                outline=ENCRE,
                width=6
            )

            self.couronnes_grandes.append(image)

    # ========================================================
    # DESSIN DE LA ROUE
    # ========================================================

    def dessiner_roue(self):

        if not self.taille:
            return

        angle = (
            self.roue.angle_actuel
            if hasattr(self, "roue")
            else 0
        )

        image = self.fond.copy()

        disque = self.disque.rotate(
            angle,
            Image.BILINEAR
        )

        image.paste(disque, (0, 0), disque)

        couronne = self.couronnes[self.phase]

        image.paste(
            couronne,
            (0, 0),
            couronne
        )

        self.photo.paste(image)

    # ========================================================
    # LUMIÈRES CLIGNOTANTES
    # ========================================================

    def _animer_lumieres(self):

        if not self.root.winfo_exists():
            return

        self.phase = (self.phase+1) % 4

        if hasattr(self, "roue") and not self.roue.rotation_en_cours:
            self.dessiner_roue()

        for i, lampe in enumerate(self.canvas.find_withtag("lampe")):
            self.canvas.itemconfig(
                lampe, fill=AMPOULES[(i+self.phase) % 4])

        for lumiere in self.lumieres:
            if random.random() < 0.3:
                self.canvas.itemconfig(
                    lumiere, fill=random.choice(AMPOULES))

        self.root.after(500, self._animer_lumieres)

    # ========================================================
    # PERSONNAGES ANIMÉS
    # ========================================================

    def _preparer_persos(self):
        """Dessine une seule fois toutes les images des animations."""
        self.images_persos = {}

        for cle, (nom, base, largeur, nb) in SPRITES.items():
            self.images_persos[cle] = Animation(
                nom, self.px(largeur) / base, nb)

        # on prépare le reste petit à petit, sans bloquer le jeu
        a_faire = [(anim, i) for anim in self.images_persos.values()
                   for i in range(len(anim))]

        def preparer():
            if a_faire:
                anim, i = a_faire.pop(0)
                anim[i]
                self.root.after(40, preparer)

        self.root.after(1000, preparer)

    def _placer_bonhomme(self, zone, h):
        self.canvas.delete("bonhomme")
        debut, fin = zone
        image = self.images_persos["bonhomme"][0]
        self.item_bonhomme = None
        if fin - debut > image.width():
            self.item_bonhomme = self.canvas.create_image(
                debut + (fin-debut)*0.64, h - image.height()/2 - self.px(12),
                image=image, tags="bonhomme")

    def _animer_bonhomme(self, pas=0):
        if not self.root.winfo_exists():
            return
        if self.item_bonhomme:
            images = self.images_persos["bonhomme"]
            self.canvas.itemconfig(
                self.item_bonhomme, image=images[pas % len(images)])
        self.root.after(110, self._animer_bonhomme, pas+1)

    def _etoile_filante(self, pas=0, depart=None):
        if not self.root.winfo_exists():
            return
        if not self.taille_decor:
            self.root.after(1000, self._etoile_filante)
            return
        c, e = self.canvas, self.e
        c.delete("filante")
        if depart is None:
            depart = (random.uniform(0, self.taille_decor[0]*0.7),
                      random.uniform(self.px(50), self.px(160)))
        if pas < 30:
            x, y = depart[0] + pas*13*e, depart[1] + pas*4*e
            c.create_line(x-55*e, y-17*e, x, y, fill="#BFD0FF",
                          width=2*e, tags="filante")
            c.create_oval(x-3*e, y-3*e, x+3*e, y+3*e, fill="#FFF6C8",
                          outline="", tags="filante")
            self._ordonner()
            self.root.after(30, self._etoile_filante, pas+1, depart)
        else:
            self.root.after(random.randint(5000, 11000), self._etoile_filante)

    def _lancer_au_sol(self):
        # on passe en revue tous les groupes avant de recommencer
        if not self.ordre_sol:
            self.ordre_sol = ["renne", "famille", "lapins", "troupeau"]
            random.shuffle(self.ordre_sol)
        self._faire_passer(self.ordre_sol.pop(), self._lancer_au_sol)

    def _lancer_traineau(self):
        self._faire_passer("traineau", self._lancer_traineau)

    def _faire_passer(self, groupe, relancer):

        if not self.root.winfo_exists():
            return

        if not self.taille_decor:
            self.root.after(300, self._faire_passer, groupe, relancer)
            return

        membres = []
        for cle, retard in PASSAGES[groupe][0]:
            image = self.images_persos[cle][0]
            item = self.canvas.create_image(
                -image.width(), -500, image=image, tags="perso")
            membres.append((item, cle, self.px(retard)))

        self._ordonner()
        depart = -self.images_persos[membres[0][1]][0].width()/2
        self._avancer(membres, groupe, depart, 0, relancer)

    def _avancer(self, membres, groupe, x, pas, relancer):

        if not self.root.winfo_exists():
            return

        w, h = self.taille_decor
        fini = True

        for n, (item, cle, retard) in enumerate(membres):
            images = self.images_persos[cle]
            image = images[(pas//2 + n*4) % len(images)]   # pas décalés

            if groupe == "traineau":    # il vole dans le ciel en ondulant
                y = self.px(88) + math.sin(pas/18)*self.px(14)
            else:                       # il marche sur la neige
                y = h - image.height()/2 - self.px(4)

            self.canvas.coords(item, x-retard, y)
            self.canvas.itemconfig(item, image=image)

            if x - retard < w + image.width()/2:
                fini = False

        if not fini:
            self.root.after(
                PAS_MS, self._avancer, membres, groupe,
                x + PASSAGES[groupe][1]*self.e, pas+1, relancer)
        else:
            for item, _, _ in membres:
                self.canvas.delete(item)
            self.root.after(random.randint(3000, 7000), relancer)

    # ========================================================
    # COMMANDES DE LA ROUE
    # ========================================================

    def _sur_la_roue(self, event):
        dx = event.x - self.centre[0]
        dy = event.y - self.centre[1]
        return math.hypot(dx, dy) <= self.taille/2

    def _survol(self, event):
        self.canvas.config(
            cursor="hand2" if self._sur_la_roue(event) else "")

    def _clic_presse(self, event):

        if self._sur_la_roue(event) and not self.roue.rotation_en_cours:
            self.roue.commencer()

    def _clic_relache(self, event):
        self.roue.arreter()

    # ========================================================
    # JAUGE, MESSAGE ET SCORES (sur un parchemin)
    # ========================================================

    def _ecrire(self, x, y, texte, taille, couleur, ancre="center", **plus):
        return self.canvas.create_text(
            x, y, text=texte, fill=couleur, anchor=ancre,
            font=(TITRE, -self.px(taille), "bold"), tags="panneau", **plus)

    def _dessiner_panneau(self):
        if not self.taille_decor:
            return
        c, px, e = self.canvas, self.px, self.e
        c.delete("panneau")
        w, h = self.taille_decor

        largeur = 340                               # en unités avant zoom
        hauteur = max(360, round(h / e) - 225)
        gauche, haut = w - px(largeur + 45), px(135)
        droite, bas = gauche + px(largeur), haut + px(hauteur)
        milieu = (gauche + droite) / 2

        self.photo_panneau = ImageTk.PhotoImage(
            deco.rouleau(largeur, hauteur, e, deco.STYLE))
        c.create_image(gauche - px(deco.MARGE), haut - px(deco.MARGE),
                       image=self.photo_panneau, anchor="nw", tags="panneau")

        # à qui le tour, sur un ruban rouge
        couleur_tour = deco.couleur_joueur(self.gestion_joueurs.index_actuel)
        encre_tour = deco.encre_sur(couleur_tour)
        self.photo_ruban = ImageTk.PhotoImage(
            deco.pastille(largeur - 50, 68, e, couleur_tour, OR, 8))
        c.create_image(milieu, haut + px(66), image=self.photo_ruban,
                       tags="panneau")
        joueurs = self.gestion_joueurs.joueurs
        nom = self.gestion_joueurs.actuel.nom
        self._ecrire(milieu, haut + px(48), "Au tour de", 14, encre_tour)
        self._ecrire(milieu, haut + px(76), nom[:16], 26, encre_tour)

        # les scores
        self._ecrire(milieu, haut + px(124), "La hotte des scores", 19,
                     deco.ROUGE_FONCE)
        colonnes = 2 if len(joueurs) > 5 else 1
        rangees = -(-len(joueurs) // colonnes)
        place = hauteur - 145 - 140
        pas = min(36, place / max(1, rangees))
        l_col = (largeur - 44) / colonnes
        for i, joueur in enumerate(joueurs):
            rang, colonne = divmod(i, colonnes)
            x = gauche + px(22 + colonne*l_col)
            fin = x + px(l_col - 6)
            y = haut + px(145 + pas/2 + rang*pas)
            actuel = i == self.gestion_joueurs.index_actuel
            if actuel:
                c.create_rectangle(x, y - px(pas/2 - 1), fin, y + px(pas/2 - 1),
                                   fill=deco.couleur_joueur(i), outline=OR, width=px(2),
                                   tags="panneau")
            r = px(min(7, pas*0.28))
            c.create_oval(x + px(9) - r, y - r, x + px(9) + r, y + r,
                          fill=deco.couleur_joueur(i),
                          outline="#FFFFFF" if actuel else OR,
                          tags="panneau")
            taille = min(16 if colonnes == 1 else 14, pas*0.6)
            court = 12 if colonnes == 1 else 9
            texte = joueur.nom if len(joueur.nom) <= court \
                else joueur.nom[:court-1] + "…"
            self._ecrire(x + px(22), y, texte, taille,
                         deco.encre_sur(deco.couleur_joueur(i)) if actuel
                         else ENCRE, "w")
            unite = " pts" if colonnes == 1 else ""
            self._ecrire(fin - px(8), y, f"{joueur.score}{unite}", taille,
                         deco.encre_sur(deco.couleur_joueur(i)) if actuel
                         else deco.ROUGE_FONCE, "e")

        # la jauge d'élan
        self._ecrire(milieu, bas - px(125), "Élan du lancer", 15,
                     deco.ROUGE_FONCE)
        self.photo_jauge = ImageTk.PhotoImage(
            deco.pastille(largeur - 56, 20, e, "#FFF4DC", OR))
        c.create_image(milieu, bas - px(103), image=self.photo_jauge,
                       tags="panneau")
        self.boite_jauge = (gauche + px(36), bas - px(108),
                            droite - px(36), bas - px(98))
        self.progression = c.create_rectangle(
            0, 0, 0, 0, outline="", tags="panneau")
        self.actualiser_jauge(self.progres)

        # le message de la partie
        self.item_statut = self._ecrire(
            milieu, bas - px(58), self.statut, 15, SAPIN,
            width=px(largeur - 60), justify="center")

    def actualiser_jauge(self, progression):
        progression = max(0.0, min(progression, 1.0))
        self.progres = progression
        if not self.canvas.find_withtag("panneau"):
            return

        if progression < 0.5:
            debut, fin, t = SAPIN, OR, progression*2
        else:
            debut, fin, t = OR, ROUGE, progression*2-1
        rvb = tuple(
            round(int(debut[i:i+2], 16)*(1-t) + int(fin[i:i+2], 16)*t)
            for i in (1, 3, 5))

        x1, y1, x2, y2 = self.boite_jauge
        self.canvas.coords(
            self.progression, x1, y1, x1 + (x2-x1)*progression, y2)
        self.canvas.itemconfig(
            self.progression, fill="#%02x%02x%02x" % rvb,
            state="normal" if progression else "hidden")

    def afficher_statut(self, message):
        self.statut = message
        if self.canvas.find_withtag("panneau"):
            self.canvas.itemconfig(self.item_statut, text=message)

    def actualiser_scores(self):
        self._dessiner_panneau()
        self._ordonner()
