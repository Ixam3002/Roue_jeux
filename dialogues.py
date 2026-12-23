"""Fenêtres de Noël : l'accueil, la classe Message (annonces) et Dialogue (réponses)."""

import math
import random
import re
import tkinter as tk
from tkinter import font as tkfont

from PIL import ImageTk

import dessins
import parchemin as deco

NUIT = "#0B2545"
ROUGE = "#B3122E"
SAPIN = "#146B3A"
OR = "#F2C14E"
NEIGE = "#F7FBFF"
CREME = "#FFF4DC"
ENCRE = "#3A2310"

TITRE = "Georgia"

LARGEUR = 640        # largeur des boîtes de dialogue
BANDEAU = 190        # hauteur laissée à l'illustration

# illustration : (fonction de dessins.py, largeur de base, largeur affichée)
IMAGES = {
    "renne": ("renne", 215, 180),
    "troupeau": ("renne", 215, 140),
    "pingouin": ("pingouin", 130, 100),
    "bonhomme": ("bonhomme", 150, 100),
    "lapin": ("lapin", 110, 100),
    "lutin": ("lutin", 170, 165),
    "cadeau": ("cadeau", 170, 165),
    "traineau": ("traineau", 470, 340),
}

CONFETTIS = ["#FF4D4D", "#FFD23F", "#2FB8C6", "#4CC96B", "#B46BE0"]


class _Base:
    """Ce que toutes les fenêtres ont en commun."""

    def _ouvrir(self, parent, titre, hauteur_max):
        self.parent = parent
        self.resultat = None
        self.reponse = ""
        self.tache = None
        self.champ = None
        self.persos, self.flocons = [], []
        self.fete, self.confettis, self.etincelles = 0, [], []
        # réduit la fenêtre si l'écran est trop petit
        self.e = min(parent.winfo_fpixels("1i") / 96,
                     parent.winfo_screenheight() * 0.88 / hauteur_max)

        self.fen = tk.Toplevel(parent)
        self.fen.title(titre)
        self.fen.resizable(False, False)
        self.fen.configure(bg=NUIT)

    def _toile(self, largeur, hauteur):
        """Crée la toile avec le paysage en fond."""
        self.largeur, self.h = largeur, self.px(hauteur)
        self.canvas = tk.Canvas(self.fen, width=self.px(largeur), height=self.h,
                                bg=NUIT, highlightthickness=0)
        self.canvas.pack()
        self.fond = ImageTk.PhotoImage(deco.fond(largeur, hauteur, self.e))
        self.canvas.create_image(0, 0, image=self.fond, anchor="nw")

    def px(self, valeur):
        return round(valeur * self.e)

    def _police(self, taille, style="bold"):
        return (TITRE, -self.px(taille), style)

    def _ajuster(self, texte, taille, largeur):
        """Plus grande taille (au maximum `taille`) qui tient sur une ligne."""
        while taille > 11:
            f = tkfont.Font(root=self.fen, family=TITRE,
                            size=-self.px(taille), weight="bold")
            if f.measure(texte) <= self.px(largeur):
                break
            taille -= 1
        return taille

    def _photo_pastille(self, l, h, fond, bord, rayon=None):
        return ImageTk.PhotoImage(
            deco.pastille(l, h, self.e, fond, bord, rayon))

    def _barre(self, x, y, largeur, hauteur=62):
        """La barre bleu nuit qui porte les boutons."""
        photo = self._photo_pastille(largeur, hauteur, deco.MARINE, OR, 31)
        self.photos.append(photo)
        self.canvas.create_image(self.px(x), self.px(y), image=photo)

    def _bouton(self, x, y, libelle, valeur, numero, largeur=132):
        c, tag = self.canvas, f"bouton{numero}"
        normal, survol = ((SAPIN, "#1E8C4E") if numero == 0
                          else (ROUGE, "#D92644"))
        photos = [self._photo_pastille(largeur, 44, coul, OR)
                  for coul in (normal, survol)]
        self.photos += photos
        fond = c.create_image(self.px(x), self.px(y), image=photos[0], tags=tag)
        c.create_text(self.px(x), self.px(y), text=libelle, fill=NEIGE,
                      font=self._police(self._ajuster(libelle, 17, largeur-18)),
                      tags=tag)

        def entrer(_):
            c.itemconfig(fond, image=photos[1])
            c.config(cursor="hand2")

        def sortir(_):
            c.itemconfig(fond, image=photos[0])
            c.config(cursor="")

        c.tag_bind(tag, "<Enter>", entrer)
        c.tag_bind(tag, "<Leave>", sortir)
        c.tag_bind(tag, "<ButtonRelease-1>", lambda _: self.fermer(valeur))

    def _ficelles(self, depart_g, depart_d, arrivee_g, arrivee_d, y, tag):
        for x1, x2 in ((depart_g, arrivee_g), (depart_d, arrivee_d)):
            self.canvas.create_line(
                self.px(x1[0]), self.px(x1[1]), self.px(x2), self.px(y),
                fill=deco.OR_CLAIR, width=self.px(3), tags=tag)

    def _neige(self):
        for _ in range(30):
            x = random.uniform(self.px(14), self.px(self.largeur - 14))
            y = random.uniform(self.px(38), self.h * 0.7)
            t = self.px(random.choice([2, 3, 4]))
            self.flocons.append(self.canvas.create_oval(
                x, y, x+t, y+t, fill=NEIGE, outline=""))

    def _photo(self, nom, numero, echelle):
        return ImageTk.PhotoImage(dessins.image(nom, numero, echelle))

    # ---------- confettis et feux d'artifice ----------

    def _preparer_fete(self, fete, w):
        self.fete = fete
        self.confettis, self.etincelles = [], []
        if not fete:
            return
        for _ in range(45 * fete):
            x = random.uniform(self.px(10), w - self.px(10))
            y = random.uniform(-self.px(300), 0)
            item = self.canvas.create_rectangle(
                x, y, x + self.px(random.choice([4, 6, 8])), y + self.px(8),
                fill=random.choice(CONFETTIS), outline="")
            self.confettis.append(
                (item, random.uniform(-1.5, 1.5), random.uniform(7, 13)))

    def _feter(self, pas):
        c = self.canvas
        for item, dx, dy in self.confettis[:]:
            c.move(item, self.px(dx), self.px(dy))
            if c.coords(item)[1] > self.h:
                c.delete(item)
                self.confettis.remove((item, dx, dy))

        if self.fete < 2:
            return
        if pas % 7 == 0 and pas < 60:          # nouvelle fusée
            x = random.choice([random.uniform(60, 170),
                               random.uniform(470, 580)])
            y = random.uniform(55, 105)
            couleur = random.choice(CONFETTIS)
            for i in range(14):
                a = i * math.pi / 7
                item = c.create_oval(
                    self.px(x-3), self.px(y-3), self.px(x+3), self.px(y+3),
                    fill=couleur, outline="")
                self.etincelles.append(
                    [item, math.cos(a)*6, math.sin(a)*6, 9])
        for e in self.etincelles[:]:
            c.move(e[0], self.px(e[1]), self.px(e[2]))
            e[3] -= 1
            if e[3] <= 0:
                c.delete(e[0])
                self.etincelles.remove(e)

    def _animer(self, pas=0):
        for item, fonction, echelle, photos, decalage in self.persos:
            i = (pas + decalage) % 12
            if photos[i] is None:
                photos[i] = self._photo(fonction, i, echelle)
            self.canvas.itemconfig(item, image=photos[i])
        for flocon in self.flocons:
            self.canvas.move(flocon, 0, self.px(2))
            if self.canvas.coords(flocon)[1] > self.px(BANDEAU - 12):
                self.canvas.move(flocon, 0, -self.px(BANDEAU - 45))
        if self.persos and getattr(self, "nouveau", None) and self.nouveau[1]:
            self.canvas.move(self.nouveau[0], 0, self.px(10))
            self.nouveau[1] -= 1
        self._feter(pas)
        self.tache = self.fen.after(70, self._animer, pas + 1)

    def _animer(self, pas=0):
        for item, fonction, echelle, photos, decalage in self.persos:
            i = (pas + decalage) % 12
            if photos[i] is None:
                photos[i] = self._photo(fonction, i, echelle)
            self.canvas.itemconfig(item, image=photos[i])
        for flocon in self.flocons:
            self.canvas.move(flocon, 0, self.px(2))
            if self.canvas.coords(flocon)[1] > self.h * 0.72:
                self.canvas.move(flocon, 0, -self.h * 0.66)
        self._feter(pas)
        self.tache = self.fen.after(70, self._animer, pas + 1)

    def _centrer(self):
        p = self.parent
        p.update_idletasks()
        w, h = self.px(self.largeur), self.h
        if p.winfo_viewable():      # au-dessus du jeu
            self.fen.transient(p)
            x = p.winfo_rootx() + (p.winfo_width() - w) // 2
            y = p.winfo_rooty() + (p.winfo_height() - h) // 2
        else:                       # jeu pas encore affiché : centre écran
            x = (p.winfo_screenwidth() - w) // 2
            y = (p.winfo_screenheight() - h) // 3
        self.fen.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _touches(self, entree):
        self.fen.bind("<Return>", lambda _: self.fermer(entree))
        self.fen.bind("<Escape>", lambda _: self.fermer(None))
        self.fen.protocol("WM_DELETE_WINDOW", lambda: self.fermer(None))

    def _prendre_la_main(self):
        self.fen.lift()
        self.fen.wait_visibility()
        self.fen.grab_set()
        (self.champ or self.fen).focus_force()


class Fenetre(_Base):
    """Une boîte sur parchemin. Utiliser Message ou Dialogue."""

    def __init__(self, parent, titre, texte, image, boutons,
                 saisie=False, couleur=ROUGE, fete=0, parchemin=False):
        self._ouvrir(parent, titre, 760)
        self.photos = []
        style = deco.STYLE
        corps, haut = 430, BANDEAU + 36          # largeur et haut du parchemin
        gauche = (LARGEUR - corps) / 2
        milieu = LARGEUR / 2

        # on mesure d'abord le texte pour connaître la hauteur
        essai = tk.Canvas(self.fen)
        taille = 22 if parchemin else 18
        item = essai.create_text(0, 0, text=texte, anchor="nw",
                                 justify="center", width=self.px(corps - 56),
                                 font=self._police(taille, "bold"))
        h_texte = (essai.bbox(item)[3] - essai.bbox(item)[1]) / self.e
        essai.destroy()

        h_corps = 78 + max(h_texte, 44) + (66 if saisie else 0) + 26
        # un bouton « nom (score) » avec un numéro de joueur = bouton coloré
        joueurs = {v: m for libelle, v in boutons
                   if type(v) is int
                   and (m := re.fullmatch(r"(.+) \((-?\d+)\)", libelle))}
        par_ligne = 4 if len(boutons) > 6 else 3
        hauteur_ligne = 62 if joueurs else 54
        lignes = [boutons[i:i+par_ligne]
                  for i in range(0, len(boutons), par_ligne)]
        bas = haut + h_corps
        y_barre = bas + 70
        self._toile(LARGEUR, int(y_barre + len(lignes)*hauteur_ligne + 6))
        c = self.canvas
        self._neige()

        self._ficelles((milieu-50, BANDEAU-6), (milieu+50, BANDEAU-6),
                       gauche+20, gauche+corps-20, haut, "ficelles")

        self.rouleau = ImageTk.PhotoImage(deco.rouleau(
            corps, int(h_corps), self.e, style, ruban=style == "A3"))
        c.create_image(self.px(gauche-deco.MARGE), self.px(haut-deco.MARGE),
                       image=self.rouleau, anchor="nw")

        if style == "A3":                        # titre sur le ruban
            couleur = "#FFF0B8"
        c.create_text(
            self.px(milieu), self.px(haut+34), text=titre, fill=couleur,
            font=self._police(self._ajuster(titre, 25, corps-56)))
        c.create_text(
            self.px(milieu), self.px(haut + 70 + max(h_texte, 44)/2),
            text=texte, fill=ENCRE, justify="center",
            width=self.px(corps - 56), font=self._police(taille, "bold"))

        if saisie:
            y = haut + 78 + max(h_texte, 44) + 24
            self.cadre_champ = self._photo_pastille(324, 46, CREME, OR)
            c.create_image(self.px(milieu), self.px(y), image=self.cadre_champ)
            self.champ = tk.Entry(
                c, font=self._police(20), justify="center", bg=CREME,
                fg=ENCRE, relief="flat", highlightthickness=0,
                insertbackground=ENCRE)
            c.create_window(self.px(milieu), self.px(y), window=self.champ,
                            width=self.px(270), height=self.px(34))

        # les boutons, sur une seule barre
        for n, ligne in enumerate(lignes):
            y = y_barre + n*hauteur_ligne
            if n == 0:
                ajout = (len(lignes)-1) * hauteur_ligne
                self._barre(milieu, y + ajout/2,
                            max(map(len, lignes))*146 + 30,
                            hauteur_ligne + 10 + ajout)
            for i, (libelle, valeur) in enumerate(ligne):
                x = milieu + (i - (len(ligne)-1)/2) * 146
                numero = n*par_ligne + i
                if valeur in joueurs:
                    nom, score = joueurs[valeur].groups()
                    self._bouton_joueur(x, y, nom, score, valeur, numero)
                else:
                    if len(libelle) > 16:
                        libelle = libelle[:15] + "…"
                    self._bouton(x, y, libelle, valeur, numero)

        self._illustration(image)
        self._preparer_fete(fete, self.px(LARGEUR))
        self._touches(boutons[0][1])
        self._centrer()

    def _bouton_joueur(self, x, y, nom, score, valeur, numero):
        c, tag = self.canvas, f"bouton{numero}"
        couleur = deco.couleur_joueur(valeur)
        photos = [ImageTk.PhotoImage(deco.bouton_joueur(136, 48, self.e, coul))
                  for coul in (couleur, deco.teinte(couleur, "#FFFFFF", .22))]
        self.photos += photos
        fond = c.create_image(self.px(x), self.px(y), image=photos[0], tags=tag)
        encre = deco.encre_sur(couleur)
        court = nom if len(nom) <= 14 else nom[:13] + "…"
        c.create_text(self.px(x), self.px(y-1), text=court, fill=encre,
                      font=self._police(self._ajuster(court, 17, 116)),
                      tags=tag)
        c.create_text(self.px(x), self.px(y+15), text=f"{score} pts",
                      fill=encre, font=self._police(11), tags=tag)

        def entrer(_):
            c.itemconfig(fond, image=photos[1])
            c.config(cursor="hand2")

        def sortir(_):
            c.itemconfig(fond, image=photos[0])
            c.config(cursor="")

        c.tag_bind(tag, "<Enter>", entrer)
        c.tag_bind(tag, "<Leave>", sortir)
        c.tag_bind(tag, "<ButtonRelease-1>", lambda _: self.fermer(valeur))

    def _ajouter_perso(self, nom, x, y, largeur, decalage=0):
        fonction, base, _ = IMAGES[nom]
        echelle = self.px(largeur) / base
        photos = [None] * 12
        photos[decalage] = self._photo(fonction, decalage, echelle)
        item = self.canvas.create_image(
            self.px(x), self.px(y), image=photos[decalage], anchor="s")
        self.persos.append((item, fonction, echelle, photos, decalage))

    def _illustration(self, nom):
        milieu, bas = LARGEUR/2, BANDEAU + 4
        largeur = IMAGES[nom][2]
        if nom == "troupeau":
            for i, x in enumerate((-150, 0, 150)):
                self._ajouter_perso(nom, milieu + x, bas, largeur, i*4)
        else:
            self._ajouter_perso(nom, milieu, bas, largeur)

    def fermer(self, valeur):
        self.resultat = valeur
        if self.champ is not None:
            self.reponse = self.champ.get()
        if self.tache:
            self.fen.after_cancel(self.tache)
        self.fen.destroy()

    def attendre(self):
        """Affiche la fenêtre et attend que le joueur la ferme."""
        self._animer()
        self._prendre_la_main()
        self.parent.wait_window(self.fen)

class Accueil(_Base):
    """La première fenêtre : la liste du Père Noël. Elle reste ouverte
    tant qu'on ajoute des joueurs."""

    L, H = 900, 640

    def __init__(self, parent):
        self._ouvrir(parent, "La liste du Père Noël", self.H)
        self.photos = []
        self._toile(self.L, self.H)
        c = self.canvas
        self.action = tk.StringVar(self.fen)
        self.nombre = 0

        for decalage, coul in ((3, ROUGE), (0, "#FFFFFF")):
            c.create_text(
                self.px(450+decalage), self.px(68+decalage),
                text="La liste du Père Noël", fill=coul, font=self._police(40))
        self._neige()

        # le traîneau du Père Noël et ses rennes
        echelle = self.px(430) / 470
        # toutes les images sont prêtes d'avance : pas de saccades ensuite
        photos = [self._photo("traineau", i, echelle) for i in range(12)]
        item = c.create_image(self.px(246), self.px(97), image=photos[0],
                              anchor="nw")
        self.persos.append((item, "traineau", echelle, photos, 0))

        # la barre du bas : prénom, Ajouter, Commencer
        self._barre(450, 589, 580, 64)
        self.cadre_champ = self._photo_pastille(252, 46, CREME, OR)
        c.create_image(self.px(299), self.px(589), image=self.cadre_champ)
        limite = (self.fen.register(lambda texte: len(texte) <= 14), "%P")
        self.champ = tk.Entry(
            c, font=self._police(18), justify="center", bg=CREME, fg=ENCRE,
            relief="flat", highlightthickness=0, insertbackground=ENCRE,
            validate="key", validatecommand=limite)
        c.create_window(self.px(299), self.px(589), window=self.champ,
                        width=self.px(204), height=self.px(34))
        self.indice = tk.Label(
            self.champ, text="Ton prénom…", font=self._police(17, "normal"),
            bg=CREME, fg="#9A8F7A", bd=0)
        self.indice.bind("<Button-1>", lambda _: self.champ.focus_set())
        self.champ.bind("<KeyRelease>", lambda _: self._maj_indice())
        self._maj_indice()
        self._bouton(496, 589, "Ajouter", "ajouter", 0)
        self._bouton(645, 589, "Commencer", "commencer", 1, 154)

        self._touches("ajouter")
        self.liste([])
        self._centrer()

    def _maj_indice(self):
        if self.champ.get():
            self.indice.place_forget()
        else:           # à droite du curseur, pour qu'il reste visible
            self.indice.place(relx=0.52, rely=0.5, anchor="center")

    def liste(self, noms):
        """Redessine le parchemin avec les joueurs inscrits."""
        c, px, style = self.canvas, self.px, deco.STYLE
        c.delete("liste")
        nouveau = len(noms) > self.nombre
        self.nombre = len(noms)

        if style == "A4":
            corps, haut, h_corps, colonnes = 476, 300, 222, 2
            par_colonne = max(4, math.ceil(min(len(noms), 16) / 2))
        else:
            colonnes = 2 if len(noms) > 5 else 1
            corps = 400 if colonnes == 2 else 284
            haut, h_corps = 288, 232
            par_colonne = max(4, math.ceil(min(len(noms), 16) / colonnes))
        gauche = 450 - corps/2

        self._ficelles((398, 243), (472, 243), gauche+12, gauche+corps-12,
                       haut, "liste")
        self.rouleau = ImageTk.PhotoImage(deco.rouleau(
            corps, h_corps, self.e, style, ruban=style == "A3"))
        c.create_image(px(gauche-deco.MARGE), px(haut-deco.MARGE),
                       image=self.rouleau, anchor="nw", tags="liste")

        def ecrire(x, y, texte, taille, coul, ancre="center", tags="liste"):
            c.create_text(px(x), px(y), text=texte, fill=coul, anchor=ancre,
                          font=self._police(taille), tags=tags)

        if style == "A4":
            c.create_line(px(450), px(haut+2), px(450), px(haut+h_corps-2),
                          fill="#8A5A28", width=px(3), tags="liste")
            ecrire(450-corps/4, haut+32, "Le grand livre", 19, deco.ROUGE_FONCE)
            ecrire(450+corps/4, haut+32, "des joueurs sages", 17,
                   deco.ROUGE_FONCE)
        else:
            ecrire(450, haut+(34 if style == "A3" else 38), "Joueurs sages",
                   22, "#FFF0B8" if style == "A3" else deco.ROUGE_FONCE)

        if not noms:
            ecrire(450 if style != "A4" else 450-corps/4, haut+110,
                   "Qui joue ce soir ?", 17, "#7A5A30")
            return

        affiches = list(noms)
        if len(affiches) > 16:
            affiches = affiches[:15] + [f"et {len(noms)-15} autres"]
        pas = min(36, 148 / par_colonne)
        l_col = corps / colonnes
        for i, nom in enumerate(affiches):
            colonne, rang = divmod(i, par_colonne)
            if style == "A4" or colonnes == 2:
                x = gauche + colonne*l_col + 30
                fin = x + l_col - 60
            else:
                x, fin = gauche + 62, gauche + corps - 48
            y = haut + 66 + pas/2 + rang*pas
            tags = ("liste", f"nom{i}")
            r = min(10, pas*0.3)
            c.create_oval(px(x-r), px(y-r), px(x+r), px(y+r),
                          fill=deco.couleur_joueur(i),
                          outline=deco.OR_CLAIR, width=px(2), tags=tags)
            taille = self._ajuster(nom, int(min(22, pas*0.65)), fin-x-20)
            ecrire(x+22, y, nom, taille, ENCRE, "w", tags)
            c.create_line(px(x-12), px(y+pas/2), px(fin), px(y+pas/2),
                          fill="#C49C66", tags="liste")

        if nouveau:             # le dernier inscrit arrive en glissant
            tag = f"nom{len(affiches)-1}"
            c.move(tag, -px(36), 0)

            def glisser(reste=6):
                c.move(tag, px(6), 0)
                if reste > 1:
                    self.fen.after(30, glisser, reste-1)

            glisser()

    def fermer(self, valeur):
        # champ vide : « Ajouter » ne lance pas la partie par erreur
        if valeur == "ajouter" and not self.champ.get().strip():
            return
        self.resultat = valeur
        self.action.set(valeur or "commencer")

    def attendre(self):
        """Attend un clic. Renvoie (nom tapé, True s'il faut commencer)."""
        if self.tache is None:
            self._animer()
            self._prendre_la_main()
        self.champ.focus_set()
        self.fen.wait_variable(self.action)
        nom = self.champ.get().strip()
        commencer = self.action.get() != "ajouter"
        self.champ.delete(0, "end")
        self._maj_indice()
        if commencer:
            self.fen.after_cancel(self.tache)
            self.fen.destroy()
        return nom, commencer

class Message:
    """Une annonce avec un seul bouton."""

    @staticmethod
    def afficher(parent, titre, texte, image="renne", couleur=ROUGE,
                 bouton="Continuer", fete=0):
        Fenetre(parent, titre, texte, image, [(bouton, True)],
                couleur=couleur, fete=fete).attendre()


class Dialogue:
    """Une fenêtre qui attend une réponse du joueur."""

    @staticmethod
    def saisie(parent, titre, texte, image="bonhomme", parchemin=False):
        """Renvoie le texte tapé, ou None si le joueur annule."""
        f = Fenetre(parent, titre, texte, image,
                    [("Valider", True), ("Annuler", None)], saisie=True,
                    parchemin=parchemin)
        f.attendre()
        return f.reponse if f.resultat else None

    @staticmethod
    def choix(parent, titre, texte, options, image="lapin"):
        """options = [(libellé, valeur), ...]. Renvoie la valeur choisie."""
        f = Fenetre(parent, titre, texte, image, options)
        f.attendre()
        return f.resultat

    @staticmethod
    def oui_non(parent, titre, texte, image="cadeau"):
        """Par exemple pour proposer un mini-jeu. Renvoie True ou False."""
        return bool(Dialogue.choix(
            parent, titre, texte, [("Oui !", True), ("Non", False)], image))

    _accueil = None

    @staticmethod
    def nom_joueur(parent, noms):
        """Renvoie (nom tapé, True s'il faut commencer la partie)."""
        if Dialogue._accueil is None:
            Dialogue._accueil = Accueil(parent)
        Dialogue._accueil.liste(noms)
        nom, commencer = Dialogue._accueil.attendre()
        if commencer:
            Dialogue._accueil = None
        return nom, commencer
