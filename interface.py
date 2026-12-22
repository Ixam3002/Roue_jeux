"""Interface graphique Tkinter de la roue de la fortune."""

import math
import tkinter as tk
from tkinter import ttk

from roue import Roue


class Interface:
    def __init__(self, root, cases_texte, gestion_joueurs, callback_manche):
        self.root = root
        self.cases_texte = cases_texte
        self.gestion_joueurs = gestion_joueurs
        self.callback_manche = callback_manche

        self.rayon = 270
        self.centre_x = 310
        self.centre_y = 310
        self.nb_cases = len(cases_texte)
        palette = ["#FF595E", "#FFCA3A", "#8AC926", "#1982C4", "#6A4C93"]
        self.colors_cases = [palette[i % len(palette)] for i in range(self.nb_cases)]

        self.root.title("La roue de la fortune")
        self.root.geometry("1120x760")
        self.root.minsize(1000, 700)
        self.root.configure(bg="#F3F4F6")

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
        self.canvas.bind("<ButtonRelease-1>", self._clic_relache)
        self.dessiner_roue()
        self.actualiser_scores()

    def _creer_interface(self):
        titre = tk.Label(
            self.root,
            text="LA ROUE DE LA FORTUNE",
            font=("Arial", 22, "bold"),
            bg="#F3F4F6",
            fg="#202938",
        )
        titre.pack(pady=(15, 5))

        contenu = tk.Frame(self.root, bg="#F3F4F6")
        contenu.pack(fill="both", expand=True, padx=20, pady=10)

        zone_roue = tk.Frame(contenu, bg="#F3F4F6")
        zone_roue.pack(side="left", padx=(0, 20))

        self.canvas = tk.Canvas(
            zone_roue,
            width=620,
            height=620,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack()

        panneau = tk.Frame(
            contenu,
            bg="white",
            padx=20,
            pady=20,
            highlightthickness=1,
            highlightbackground="#D9DEE7",
        )
        panneau.pack(side="left", fill="both", expand=True)

        tk.Label(
            panneau, text="TOUR DE JEU",
            font=("Arial", 13, "bold"), bg="white", fg="#657084"
        ).pack(anchor="w")

        self.label_joueur = tk.Label(
            panneau, text="", font=("Arial", 20, "bold"),
            bg="white", fg="#1982C4"
        )
        self.label_joueur.pack(anchor="w", pady=(5, 20))

        tk.Label(
            panneau, text="SCORES",
            font=("Arial", 13, "bold"), bg="white", fg="#657084"
        ).pack(anchor="w")

        self.zone_scores = tk.Frame(panneau, bg="white")
        self.zone_scores.pack(fill="x", pady=(8, 20))

        tk.Label(
            panneau, text="JAUGE DE LANCEMENT",
            font=("Arial", 11, "bold"), bg="white", fg="#657084"
        ).pack(anchor="w")

        self.jauge = tk.Canvas(
            panneau, width=400, height=26,
            bg="#E5E7EB", highlightthickness=0
        )
        self.jauge.pack(fill="x", pady=(8, 5))
        self.jauge.create_rectangle(
            0, 0, 400, 26, fill="#E5E7EB", outline=""
        )
        self.progression = self.jauge.create_rectangle(
            0, 0, 0, 26, fill="#22C55E", outline=""
        )

        self.label_progression = tk.Label(
            panneau, text="Maintenez le clic sur la roue pour la lancer.",
            font=("Arial", 10), bg="white", fg="#657084",
            wraplength=360, justify="left"
        )
        self.label_progression.pack(anchor="w", pady=(5, 20))

        self.label_statut = tk.Label(
            panneau, text="En attente du premier lancer.",
            font=("Arial", 12, "bold"), bg="white", fg="#202938",
            wraplength=360, justify="left"
        )
        self.label_statut.pack(anchor="w", pady=(5, 15))


    def dessiner_roue(self):
        self.canvas.delete("roue")
        x0 = self.centre_x - self.rayon
        y0 = self.centre_y - self.rayon
        x1 = self.centre_x + self.rayon
        y1 = self.centre_y + self.rayon
        angle_case = 360 / self.nb_cases
        angle_rotation = self.roue.angle_actuel if hasattr(self, "roue") else 0

        for i, couleur in enumerate(self.colors_cases):
            debut = i * angle_case + angle_rotation
            self.canvas.create_arc(
                x0, y0, x1, y1,
                start=debut, extent=angle_case,
                fill=couleur, outline="white", width=2,
                tags="roue",
            )

            milieu = math.radians(debut + angle_case / 2)
            rayon_texte = self.rayon * 0.66
            x = self.centre_x + rayon_texte * math.cos(milieu)
            y = self.centre_y - rayon_texte * math.sin(milieu)
            self.canvas.create_text(
                x, y, text=str(self.cases_texte[i]),
                fill="black", font=("Arial", 11, "bold"),
                angle=(debut + angle_case / 2),
                width=85, tags="roue",
            )

        self.canvas.create_oval(
            self.centre_x - 17, self.centre_y - 17,
            self.centre_x + 17, self.centre_y + 17,
            fill="white", outline="#202938", width=2, tags="roue"
        )
        # Pointeur fixe placé en haut de la roue.
        self.canvas.create_polygon(
            self.centre_x - 17, self.centre_y - self.rayon - 8,
            self.centre_x + 17, self.centre_y - self.rayon - 8,
            self.centre_x, self.centre_y - self.rayon + 27,
            fill="#202938", outline="white", width=1, tags="roue"
        )

    def _clic_presse(self, event):
        if not self.roue.rotation_en_cours:
            self.roue.commencer()

    def _clic_relache(self, event):
        self.roue.arreter()

    def actualiser_jauge(self, progression):
        progression = max(0.0, min(progression, 1.0))
        largeur = 400 * progression
        if progression < 0.5:
            t = progression * 2
            rouge = int(34 + (221 * t))
            vert = int(197 + (58 * t))
            bleu = int(94 * (1 - t))
        else:
            t = (progression - 0.5) * 2
            rouge = 255
            vert = int(255 * (1 - t))
            bleu = 0
        couleur = f"#{rouge:02x}{vert:02x}{bleu:02x}"
        self.jauge.coords(self.progression, 0, 0, largeur, 26)
        self.jauge.itemconfig(self.progression, fill=couleur)

    def afficher_statut(self, message):
        self.label_statut.config(text=message)

    def actualiser_scores(self):
        for widget in self.zone_scores.winfo_children():
            widget.destroy()

        for index, joueur in enumerate(self.gestion_joueurs.joueurs):
            est_actuel = index == self.gestion_joueurs.index_actuel
            couleur = "#E8F4FC" if est_actuel else "#F7F8FA"
            ligne = tk.Frame(self.zone_scores, bg=couleur, padx=10, pady=8)
            ligne.pack(fill="x", pady=3)
            tk.Label(
                ligne, text=joueur.nom,
                font=("Arial", 11, "bold" if est_actuel else "normal"),
                bg=couleur, fg="#202938"
            ).pack(side="left")
            tk.Label(
                ligne, text=f"{joueur.score} pts",
                font=("Arial", 11, "bold"),
                bg=couleur, fg="#1982C4"
            ).pack(side="right")

        self.label_joueur.config(text=self.gestion_joueurs.actuel.nom)
