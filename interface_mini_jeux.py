"""Fenêtre Tkinter des mini-jeux : quiz musique, memory, calcul mental et fléchettes."""

import math
import random
import tkinter as tk
from tkinter import messagebox

from calcul_mental import generer_calculs


class InterfaceMiniJeux:
    COULEURS = ["Rouge", "Vert", "Bleu", "Noir", "Jaune"]
    CODES_COULEURS = {
        "Rouge": "#E53935",
        "Vert": "#43A047",
        "Bleu": "#1E88E5",
        "Noir": "#212121",
        "Jaune": "#FDD835",
    }
    FORMES = ["Carré", "Triangle", "Losange", "Rond", "Étoile", "Pentagone", "Hexagone"]
    CHIFFRES = [str(n) for n in range(10)]

    def __init__(self, parent, type_jeu, participants, pot, quizz_musique, callback_gagnant):
        self.parent = parent
        self.type_jeu = type_jeu.strip().lower()
        self.participants = participants
        self.pot = pot
        self.quizz_musique = quizz_musique
        self.callback_gagnant = callback_gagnant
        self.fenetre = tk.Toplevel(parent)
        self.fenetre.title(f"Mini-jeu : {type_jeu.title()}")
        self.fenetre.geometry("680x560")
        self.fenetre.minsize(560, 440)
        self.fenetre.transient(parent)
        self.fenetre.grab_set()
        self.fenetre.protocol("WM_DELETE_WINDOW", self._fermer)

        self.zone = tk.Frame(self.fenetre, padx=22, pady=18)
        self.zone.pack(fill="both", expand=True)

        tk.Label(self.zone, text=type_jeu.upper(), font=("Arial", 19, "bold")).pack(pady=(0, 8))
        noms = ", ".join(j.nom for j in participants)
        tk.Label(self.zone, text=f"Participants : {noms}", wraplength=610).pack()
        tk.Label(self.zone, text=f"Pot à gagner : {pot} points", font=("Arial", 12, "bold"),
                 fg="#1982C4").pack(pady=(4, 12))

        self.contenu = tk.Frame(self.zone)
        self.contenu.pack(fill="both", expand=True, pady=8)
        self._construire()
        self.fenetre.wait_window()

    def _bouton(self, parent, texte, commande):
        return tk.Button(parent, text=texte, command=commande, font=("Arial", 11, "bold"),
                         padx=12, pady=7, bg="#2E86DE", fg="white", activebackground="#1B6FC2")

    def _construire(self):
        if self.type_jeu == "memory":
            self._memory()
        elif self.type_jeu == "calcul mental":
            self._calcul_mental()
        elif self.type_jeu == "quizz musique":
            self._quizz_musique()
        elif self.type_jeu == "flechette":
            self._demander_gagnant("Indiquez le nom du joueur qui a gagné aux fléchettes.")
        else:
            tk.Label(self.contenu, text=f"Mini-jeu inconnu : {self.type_jeu}").pack()

    # ------------------------------------------------------------------
    # Utilitaires de dessin pour le Memory
    # ------------------------------------------------------------------
    def _dessiner_element(self, canvas, element, taille=64):
        """Dessine une couleur, une forme ou un chiffre dans un tk.Canvas."""
        canvas.delete("all")
        if element is None:
            canvas.create_text(
                taille / 2, taille / 2, text="?",
                font=("Arial", int(taille * 0.35), "bold"), fill="#94A3B8"
            )
            return

        m = taille * 0.16
        cx, cy = taille / 2, taille / 2
        r = (taille / 2) - m

        if self.categorie == "couleurs":
            couleur_hex = self.CODES_COULEURS.get(element, "#999999")
            canvas.create_oval(
                m, m, taille - m, taille - m,
                fill=couleur_hex, outline="#334155", width=2
            )
        elif self.categorie == "chiffres":
            canvas.create_text(
                cx, cy, text=element,
                font=("Arial", int(taille * 0.45), "bold"), fill="#1E293B"
            )
        elif self.categorie == "formes":
            fill_color = "#2E86DE"
            outline_color = "#1B4F72"
            if element == "Carré":
                canvas.create_rectangle(
                    m, m, taille - m, taille - m,
                    fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Rond":
                canvas.create_oval(
                    m, m, taille - m, taille - m,
                    fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Triangle":
                canvas.create_polygon(
                    cx, m, taille - m, taille - m, m, taille - m,
                    fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Losange":
                canvas.create_polygon(
                    cx, m, taille - m, cy, cx, taille - m, m, cy,
                    fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Pentagone":
                points = []
                for i in range(5):
                    angle = math.radians(-90 + i * 72)
                    points.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
                canvas.create_polygon(
                    points, fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Hexagone":
                points = []
                for i in range(6):
                    angle = math.radians(-90 + i * 60)
                    points.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
                canvas.create_polygon(
                    points, fill=fill_color, outline=outline_color, width=2
                )
            elif element == "Étoile":
                points = []
                r_int = r * 0.42
                for i in range(10):
                    angle = math.radians(-90 + i * 36)
                    rayon = r if i % 2 == 0 else r_int
                    points.extend([cx + rayon * math.cos(angle), cy + rayon * math.sin(angle)])
                canvas.create_polygon(
                    points, fill="#F59E0B", outline="#B45309", width=2
                )

    def _creer_rangee_elements(self, parent, elements, taille=68, cliquable=False, callback=None):
        """Crée une rangée horizontale de cases Canvas."""
        cadre = tk.Frame(parent)
        cases = []
        for idx, elem in enumerate(elements):
            canvas = tk.Canvas(
                cadre, width=taille, height=taille, bg="white",
                highlightthickness=2, highlightbackground="#CBD5E1",
                cursor="hand2" if cliquable else "arrow"
            )
            canvas.pack(side="left", padx=6, pady=6)
            self._dessiner_element(canvas, elem, taille=taille)
            if cliquable and callback:
                canvas.bind("<Button-1>", lambda e, i=idx: callback(i))
            cases.append(canvas)
        return cadre, cases

    # ------------------------------------------------------------------
    # Mini-jeu : Memory
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # Mini-jeu : Memory (affichage 10s -> bouton "Afficher le résultat")
    # ------------------------------------------------------------------
    def _memory(self):
        """Affiche une série visuelle 10 secondes, puis propose d'afficher le résultat."""
        self.categorie = random.choice(("couleurs", "formes", "chiffres"))
        self.source_memory = {
            "couleurs": self.COULEURS,
            "formes": self.FORMES,
            "chiffres": self.CHIFFRES,
        }[self.categorie]
        longueur = 5 if self.categorie != "chiffres" else 6
        self.sequence = [random.choice(self.source_memory) for _ in range(longueur)]

        titres = {
            "couleurs": "Mémorisez la série de couleurs",
            "formes": "Mémorisez la série de formes",
            "chiffres": "Mémorisez la série de chiffres",
        }
        tk.Label(
            self.contenu, text=titres[self.categorie],
            font=("Arial", 13, "bold")
        ).pack(pady=5)

        tk.Label(
            self.contenu,
            text="Regardez attentivement la série. Elle disparaîtra dans 10 secondes.",
            wraplength=590, justify="center"
        ).pack(pady=5)

        self.zone_sequence, _ = self._creer_rangee_elements(
            self.contenu, self.sequence, taille=74
        )
        self.zone_sequence.pack(pady=18)

        self.label_compteur = tk.Label(
            self.contenu, text="10", font=("Arial", 24, "bold"), fg="#1982C4"
        )
        self.label_compteur.pack(pady=5)

        self.bouton_resultat_memory = self._bouton(
            self.contenu, "Afficher le résultat",
            self._afficher_resultat_memory
        )
        self.bouton_resultat_memory.pack(pady=12)
        self.bouton_resultat_memory.config(state="disabled")

        self.secondes = 10
        self._decompte_memory()

    def _decompte_memory(self):
        if not self.fenetre.winfo_exists():
            return
        if self.secondes > 0:
            self.label_compteur.config(text=f"Temps restant : {self.secondes} s")
            self.secondes -= 1
            self.fenetre.after(1000, self._decompte_memory)
        else:
            self.zone_sequence.destroy()
            self.label_masquee = tk.Label(
                self.contenu, text="SÉRIE MASQUÉE",
                font=("Arial", 18, "bold"), fg="#64748B", pady=24
            )
            self.label_masquee.pack()
            self.label_compteur.config(text="Temps écoulé !")
            self.bouton_resultat_memory.config(state="normal")

    def _afficher_resultat_memory(self):
        """Affiche la série correcte visuellement et ouvre la désignation du gagnant."""
        if hasattr(self, "label_masquee") and self.label_masquee.winfo_exists():
            self.label_masquee.destroy()
        self.bouton_resultat_memory.config(state="disabled")
        self.label_compteur.config(text="Résultat :", fg="#16803C")

        cadre_corrige, _ = self._creer_rangee_elements(
            self.contenu, self.sequence, taille=68
        )
        cadre_corrige.pack(pady=12)

        self._demander_gagnant("Quel joueur a remporté le memory ?")


    # ------------------------------------------------------------------
    # Mini-jeu : Calcul mental (inchangé)
    # ------------------------------------------------------------------
    def _calcul_mental(self):
        """Dix opérations communes, puis une feuille individuelle par participant."""
        self.calculs = generer_calculs(10)
        self.scores_mini_jeu = {}

        tk.Label(
            self.contenu, text="Épreuve de calcul mental",
            font=("Arial", 14, "bold")
        ).pack(pady=5)
        tk.Label(
            self.contenu,
            text="Les mêmes dix opérations seront proposées à chaque joueur, "
                 "qui répondra à tour de rôle sur sa feuille personnelle.",
            wraplength=570, justify="center"
        ).pack(pady=5)

        self.zone_calculs = tk.Frame(self.contenu)
        self.zone_calculs.pack(pady=8)

        for index, (expression, _) in enumerate(self.calculs, start=1):
            tk.Label(
                self.zone_calculs, text=f"{index:>2}.  {expression}",
                font=("Arial", 12), anchor="w", width=25
            ).grid(
                row=(index - 1) // 2, column=(index - 1) % 2,
                sticky="w", padx=8, pady=3
            )

        self._bouton(
            self.contenu, "Commencer les feuilles de réponses",
            self._commencer_feuilles_calcul
        ).pack(pady=12)

    def _commencer_feuilles_calcul(self):
        self.index_feuille = 0
        self._afficher_feuille_calcul()

    def _afficher_feuille_calcul(self):
        for widget in self.contenu.winfo_children():
            widget.destroy()

        if self.index_feuille >= len(self.participants):
            self._terminer_evaluation("calcul mental")
            return

        joueur = self.participants[self.index_feuille]
        tk.Label(
            self.contenu, text=f"Feuille de réponse de {joueur.nom}",
            font=("Arial", 15, "bold")
        ).pack(pady=8)

        tk.Label(
            self.contenu,
            text="Inscrivez un résultat pour chaque opération.",
            wraplength=570
        ).pack(pady=5)

        conteneur = tk.Frame(self.contenu)
        conteneur.pack(fill="both", expand=True, pady=5)

        canvas = tk.Canvas(conteneur, height=285, highlightthickness=0)
        scrollbar = tk.Scrollbar(conteneur, orient="vertical", command=canvas.yview)
        feuille = tk.Frame(canvas)
        feuille.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=feuille, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.entrees_calcul = []
        for index, (expression, _) in enumerate(self.calculs, start=1):
            ligne = tk.Frame(feuille)
            ligne.pack(fill="x", padx=10, pady=4)

            tk.Label(
                ligne, text=f"{index}. {expression} =",
                font=("Arial", 11), width=19, anchor="w"
            ).pack(side="left")

            entree = tk.Entry(ligne, width=12, font=("Arial", 11), justify="center")
            entree.pack(side="left", padx=8)
            self.entrees_calcul.append(entree)

        self.label_progression_feuilles = tk.Label(
            self.contenu,
            text=f"Joueur {self.index_feuille + 1} sur {len(self.participants)}",
            fg="#657084"
        )
        self.label_progression_feuilles.pack(pady=4)

        self._bouton(
            self.contenu, "Valider ma feuille",
            self._valider_feuille_calcul
        ).pack(pady=8)

        if self.entrees_calcul:
            self.entrees_calcul[0].focus_set()

    def _valider_feuille_calcul(self):
        saisies = [entree.get().strip() for entree in self.entrees_calcul]
        if any(not valeur for valeur in saisies):
            messagebox.showwarning(
                "Feuille incomplète",
                "Remplissez les dix réponses avant de valider.",
                parent=self.fenetre
            )
            return

        score = 0
        for saisie, (_, resultat) in zip(saisies, self.calculs):
            try:
                valeur = float(saisie.replace(",", "."))
            except ValueError:
                valeur = None
            if valeur is not None and valeur == resultat:
                score += 1

        self.scores_mini_jeu[self.participants[self.index_feuille]] = score
        self.index_feuille += 1
        self._afficher_feuille_calcul()

    # ------------------------------------------------------------------
    # Résultats (affichage visuel de la série correcte pour le memory)
    # ------------------------------------------------------------------
    def _terminer_evaluation(self, type_jeu):
        for widget in self.contenu.winfo_children():
            widget.destroy()

        scores_tries = sorted(
            self.scores_mini_jeu.items(),
            key=lambda element: element[1],
            reverse=True
        )
        meilleur_score = scores_tries[0][1]
        gagnants = [joueur for joueur, score in scores_tries if score == meilleur_score]

        tk.Label(
            self.contenu, text="Résultats du mini-jeu",
            font=("Arial", 15, "bold")
        ).pack(pady=8)

        for joueur, score in scores_tries:
            total = len(self.sequence) if type_jeu == "memory" else len(self.calculs)
            tk.Label(
                self.contenu, text=f"{joueur.nom} : {score}/{total}",
                font=("Arial", 12, "bold" if joueur in gagnants else "normal"),
                fg="#1982C4" if joueur in gagnants else "#202938"
            ).pack(pady=3)

        if type_jeu == "memory":
            tk.Label(self.contenu, text="Série correcte :", fg="#657084").pack(pady=(8, 2))
            cadre_corrige, _ = self._creer_rangee_elements(
                self.contenu, self.sequence, taille=52
            )
            cadre_corrige.pack(pady=(0, 8))
        else:
            tk.Label(
                self.contenu,
                text="Réponses : " + " | ".join(
                    f"{expression} = {resultat}" for expression, resultat in self.calculs
                ),
                wraplength=570, fg="#657084"
            ).pack(pady=8)

        if len(gagnants) == 1:
            tk.Label(
                self.contenu, text=f"Gagnant : {gagnants[0].nom}",
                font=("Arial", 14, "bold"), fg="#16803C"
            ).pack(pady=8)
            self._bouton(
                self.contenu, "Attribuer le pot",
                lambda: self._attribuer_gagnant(gagnants)
            ).pack(pady=10)
        else:
            noms = ", ".join(j.nom for j in gagnants)
            tk.Label(
                self.contenu,
                text=f"Égalité entre : {noms}\nLe pot sera partagé équitablement.",
                font=("Arial", 12, "bold"), fg="#A16207",
                wraplength=570
            ).pack(pady=8)
            self._bouton(
                self.contenu, "Partager le pot",
                lambda: self._attribuer_gagnant(gagnants)
            ).pack(pady=10)

    def _attribuer_gagnant(self, gagnants):
        noms = [joueur.nom for joueur in gagnants]
        if self.callback_gagnant(noms):
            self._termine = True
            self._fermer()

    # ------------------------------------------------------------------
    # Quizz musique & Fléchettes (inchangés)
    # ------------------------------------------------------------------
    def _quizz_musique(self):
        tk.Label(self.contenu, text="Écoutez le morceau et devinez son titre et/ou son artiste.",
                 font=("Arial", 12), wraplength=570).pack(pady=12)
        self.label_musique = tk.Label(self.contenu, text="Connexion à Spotify…",
                                      font=("Arial", 11))
        self.label_musique.pack(pady=8)
        self.bouton_reponse = self._bouton(self.contenu, "Révéler la réponse",
                                           self._reveler_musique)
        self.bouton_reponse.pack(pady=12)
        self.bouton_reponse.config(state="disabled")

        try:
            self.quizz_musique.choisir_piste_aleatoire()
            self.quizz_musique.lancer_piste()
        except Exception as erreur:
            messagebox.showerror("Spotify indisponible", str(erreur), parent=self.fenetre)
            self.label_musique.config(
                text="Impossible de lancer Spotify. Vérifiez la configuration puis réessayez."
            )
            self.bouton_reponse.config(state="normal")
            self.bouton_reponse.config(command=self._reveler_musique)
            return

        self.label_musique.config(text="Musique en cours… (30 secondes)")
        self.fenetre.after(30000, self._fin_musique)

    def _fin_musique(self):
        if not self.fenetre.winfo_exists():
            return
        self.quizz_musique.arreter()
        self.label_musique.config(text="Le morceau est terminé. Vous pouvez révéler la réponse.")
        self.bouton_reponse.config(state="normal")

    def _reveler_musique(self):
        try:
            reponse = self.quizz_musique.obtenir_reponse()
        except Exception as erreur:
            reponse = f"Réponse indisponible : {erreur}"
        self.label_musique.config(text=f"Réponse : {reponse}", wraplength=570)
        self.bouton_reponse.config(state="disabled")
        self._demander_gagnant("Quel joueur a trouvé le morceau ?")

    def _demander_gagnant(self, consigne):
        if hasattr(self, "zone_gagnant") and self.zone_gagnant.winfo_exists():
            return
        self.zone_gagnant = tk.Frame(self.contenu)
        self.zone_gagnant.pack(fill="x", pady=15)
        tk.Label(self.zone_gagnant, text=consigne, font=("Arial", 11, "bold"),
                 wraplength=570).pack(pady=5)
        self.entree_gagnant = tk.Entry(self.zone_gagnant, font=("Arial", 12))
        self.entree_gagnant.pack(fill="x", padx=30, pady=5)
        self._bouton(self.zone_gagnant, "Valider le gagnant",
                     self._valider_gagnant).pack(pady=8)
        tk.Label(self.zone_gagnant,
                 text="Joueurs autorisés : " + ", ".join(j.nom for j in self.participants),
                 fg="#657084", wraplength=570).pack()

    def _valider_gagnant(self):
        nom = self.entree_gagnant.get().strip()
        if not nom:
            messagebox.showwarning("Nom manquant", "Saisissez le nom du gagnant.",
                                   parent=self.fenetre)
            return
        if self.callback_gagnant(nom):
            self._termine = True
            self._fermer()

    def _fermer(self):
        if not getattr(self, "_termine", False):
            confirmer = messagebox.askyesno(
                "Abandonner le mini-jeu ?",
                "Le mini-jeu va être annulé et les mises seront remboursées.",
                parent=self.fenetre,
            )
            if not confirmer:
                return
            self.callback_gagnant(None)
        try:
            if self.type_jeu == "quizz musique":
                self.quizz_musique.arreter()
        finally:
            try:
                self.fenetre.grab_release()
            except tk.TclError:
                pass
            self.fenetre.destroy()