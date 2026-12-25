"""Logique de rotation et animation de la roue."""

import random
import time


class Roue:
    def __init__(
        self,
        root,
        nombre_cases,
        dessiner_roue,
        actualiser_jauge,
        afficher_statut,
        fin_rotation,
        duree_maintien=3.0,
        duree_freinage=15000,
        duree_freinage_min=1500,
    ):
        self.root = root
        self.nombre_cases = nombre_cases
        self.dessiner_roue = dessiner_roue
        self.actualiser_jauge = actualiser_jauge
        self.afficher_statut = afficher_statut
        self.fin_rotation = fin_rotation
        self.duree_maintien = duree_maintien
        self.duree_freinage = duree_freinage
        self.duree_freinage_min = duree_freinage_min

        self.angle_total = 0.0
        self.angle_actuel = 0.0
        self.clic_en_cours = False
        self.rotation_en_cours = False
        self.temps_debut = 0.0
        self.temps_animation = 0.0
        self.angle_depart = 0.0
        self.angle_cible = 0.0

    def commencer(self):
        if self.rotation_en_cours:
            return

        self.clic_en_cours = True
        self.rotation_en_cours = True
        self.temps_debut = time.monotonic()
        self.actualiser_jauge(0)
        self.afficher_statut("Maintenez le clic, puis relâchez pour lancer la roue.")
        self._animer_maintien()

    def _animer_maintien(self):
        if not self.clic_en_cours:
            return

        duree = time.monotonic() - self.temps_debut
        progression = min(duree / self.duree_maintien, 1.0)
        self.actualiser_jauge(progression)
        self.root.after(16, self._animer_maintien)

    def arreter(self):
        if not self.clic_en_cours:
            return

        self.clic_en_cours = False
        duree = min(time.monotonic() - self.temps_debut, self.duree_maintien)
        ratio = duree / self.duree_maintien

        # 1. Distance modérée sur clic court, plus grande sur clic long
        nombre_tours = 0.35 + 2.65 * (ratio ** 1.3)
        angle_aleatoire = random.uniform(0, 360)
        delta_angle = nombre_tours * 360 + angle_aleatoire

        self.angle_depart = self.angle_total
        self.angle_cible = self.angle_depart + delta_angle

        # 2. Vitesse initiale souhaitée (en degrés/seconde) selon le maintien
        # Pour easing = 1 - (1 - t)^4, la pente initiale vaut 4 * delta_angle / T
        vitesse_init = 220 + 730 * (ratio ** 1.1)
        duree_sec = max(1.1, (4 * delta_angle) / vitesse_init)
        duree_sec = min(duree_sec, self.duree_freinage / 1000)

        self.duree_freinage_actuelle = duree_sec * 1000
        self.temps_animation = time.monotonic()
        self.afficher_statut("La roue ralentit...")
        self._animer_arret()

    def _animer_arret(self):
        temps_ecoule = (time.monotonic() - self.temps_animation) * 1000
        duree_totale = getattr(self, "duree_freinage_actuelle", self.duree_freinage)
        progression = min(temps_ecoule / duree_totale, 1.0)

        # Décélération continue jusqu'à 1.0 exact (pas de saut final).
        easing = 1.0 - (1.0 - progression) ** 4
        angle = self.angle_depart + (
            self.angle_cible - self.angle_depart
        ) * easing

        self.angle_total = angle
        self.angle_actuel = angle % 360
        self.dessiner_roue()

        if progression < 1.0:
            self.root.after(16, self._animer_arret)
            return

        self.angle_total = self.angle_cible
        self.angle_actuel = self.angle_total % 360
        self.dessiner_roue()
        self.rotation_en_cours = False
        self.actualiser_jauge(0)

        index = self.calculer_case_pointee()
        self.afficher_statut("La roue est arrêtée !")
        self.fin_rotation(index)

    def calculer_case_pointee(self):
        angle_case = 360 / self.nombre_cases
        angle_pointeur = 90
        angle_dans_roue = (angle_pointeur - self.angle_actuel) % 360
        return int(angle_dans_roue // angle_case)
