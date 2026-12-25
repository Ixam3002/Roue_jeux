"""Mini-jeux en plein écran : déroulement et chronomètres (affichage : qml/EcranJeu.qml)."""

from __future__ import annotations

import math
import threading

from PySide6.QtCore import QObject, QTimer

from roue_noel import images_mystere, memory_logique, souviens_toi
from roue_noel.couleurs import AMBRE, GRIS, ROUGE, SAPIN, couleur_joueur
from roue_noel.dialogues import Dialogue
from roue_noel.images_qml import reglages_figurine, url_forme, url_personnage
from roue_noel.lecture_sons import sons
from roue_noel.pont import pont

DUREE_MEMORY = 20           # secondes pour mémoriser la série
DUREE_SOUVIENS_TOI = 10     # secondes pour regarder la scène
DUREE_MUSIQUE = 30


class EcranJeu(QObject):
    """Base : phases « pret » → « cours » → « question » → « reponse », puis choix des gagnants.

    `etat` est envoyé tel quel au QML ; chaque bouton cliqué appelle la méthode du même nom.
    """

    GENRE = ""
    TITRE = ""
    DUREE = 10
    PAS = 1000              # millisecondes entre deux battements du chronomètre

    def __init__(self, participants, tous, pot):
        super().__init__()
        self.participants, self.tous = participants, tous
        self.gagnants = None            # None = mini-jeu abandonné
        self.choisis = []
        self.ecoule = 0
        self.actif = False
        self.etat = {"genre": self.GENRE, "titre": self.TITRE, "pot": pot, "phase": "pret",
                     "consigne": "", "reponse": "", "duree": self.DUREE, "restant": self.DUREE,
                     "boutons": [], "joueurs": []}
        self.decompte = QTimer(self)
        self.decompte.timeout.connect(self.battre)

    # ---------- affichage ----------

    def montrer(self, **valeurs):
        self.etat = {**self.etat, **valeurs}
        if self.actif:
            pont().changer(jeu=self.etat)

    @staticmethod
    def bouton(identifiant, libelle, couleur=SAPIN, possible=True):
        return {"id": identifiant, "libelle": libelle, "couleur": couleur, "possible": possible}

    def exec(self):
        """Affiche le jeu et attend sa fin."""
        self.actif = True
        pont().boutonJeu.connect(self.cliquer)
        pont().changer(jeu=self.etat)
        try:
            pont().attendre()
        finally:
            self.actif = False
            self.decompte.stop()
            pont().boutonJeu.disconnect(self.cliquer)
            self.nettoyer()
            pont().changer(jeu={})

    def nettoyer(self):
        """À redéfinir : arrêt de la musique…"""

    def cliquer(self, identifiant):
        if identifiant.startswith("joueur:"):
            self.cocher(self.participants[int(identifiant.split(":")[1])])
        elif identifiant in [b["id"] for b in self.etat["boutons"] if b["possible"]] + ["abandonner"]:
            getattr(self, identifiant)()

    # ---------- déroulement ----------

    def commencer(self):
        self.montrer(phase="cours", boutons=[])
        self.decompte.start(self.PAS)

    def battre(self):
        self.ecoule += self.PAS
        self.montrer(restant=max(0, math.ceil(self.DUREE - self.ecoule / 1000)))
        if self.ecoule >= self.DUREE * 1000:
            self.decompte.stop()
            self.temps_ecoule()

    def temps_ecoule(self):
        raise NotImplementedError

    def voir_reponse(self):
        self.choix_gagnants()

    def choix_gagnants(self):
        self.montrer(phase="reponse")
        self._montrer_gagnants()

    def _montrer_gagnants(self):
        self.montrer(
            joueurs=[{"nom": j.nom, "couleur": couleur_joueur(self.tous.index(j)),
                      "choisi": j in self.choisis} for j in self.participants],
            boutons=[self.bouton("valider", "Valider", SAPIN, bool(self.choisis)),
                     self.bouton("personne", "Personne n'a trouvé", GRIS)])

    def cocher(self, joueur):
        if self.etat["phase"] != "reponse":
            return
        if joueur in self.choisis:
            self.choisis.remove(joueur)
        else:
            self.choisis.append(joueur)
        self._montrer_gagnants()

    def valider(self):
        self.gagnants = list(self.choisis)
        pont().liberer()

    def personne(self):
        self.gagnants = []
        pont().liberer()

    def abandonner(self):
        """Croix ou Échap : le chronomètre attend la confirmation."""
        reprendre = self.decompte.isActive()
        self.decompte.stop()
        if Dialogue.oui_non("Abandonner ?", "Le mini-jeu sera annulé et les mises remboursées.",
                            "pingouin"):
            self.gagnants = None
            pont().liberer()
        elif reprendre:
            self.decompte.start(self.PAS)


class Memory(EcranJeu):
    """Une série de 10 formes à mémoriser, puis une question sur l'une d'elles."""

    GENRE, TITRE, DUREE = "memory", "Memory", DUREE_MEMORY

    def __init__(self, participants, tous, pot):
        super().__init__(participants, tous, pot)
        self.avec_couleurs = True
        self.nouvelle_serie()

    def nouvelle_serie(self):
        self.serie = memory_logique.generer_serie(self.avec_couleurs)
        self.la_question = memory_logique.poser_question(self.serie, self.avec_couleurs)
        self.montrer(
            consigne="Mémorisez la série de formes",
            cases=[{"image": url_forme(e), "numero": i} for i, e in enumerate(self.serie, 1)],
            surligne=0,
            boutons=[self.bouton("commencer", "Commencer"),
                     self.bouton("couleurs", f"Couleurs : {'oui' if self.avec_couleurs else 'non'}", GRIS)])

    def couleurs(self):
        self.avec_couleurs = not self.avec_couleurs
        self.nouvelle_serie()

    def temps_ecoule(self):
        self.montrer(phase="question", consigne=self.la_question.enonce,
                     boutons=[self.bouton("voir_reponse", "Voir la réponse", ROUGE)])

    def voir_reponse(self):
        self.montrer(reponse=self.la_question.reponse, surligne=self.la_question.position)
        self.choix_gagnants()


class SouvienToi(EcranJeu):
    """Trois personnages de Noël pendant 10 secondes, puis une question sur la scène."""

    GENRE, TITRE, DUREE = "souviens", "Souviens-toi", DUREE_SOUVIENS_TOI

    def __init__(self, participants, tous, pot):
        super().__init__(participants, tous, pot)
        self.scene = souviens_toi.generer_scene()
        self.la_question = souviens_toi.poser_question(self.scene)
        noms = [souviens_toi.PERSONNAGES[p.espece] for p in self.scene]
        self.montrer(consigne="Observez bien la scène !",
                     personnages=[{"image": url_personnage(p), "espece": p.espece,
                                   "reglages": reglages_figurine(p), "nom": n[0].upper() + n[1:]}
                                  for p, n in zip(self.scene, noms)],
                     boutons=[self.bouton("commencer", "Commencer")])

    def temps_ecoule(self):
        self.montrer(phase="question", consigne=self.la_question.enonce,
                     boutons=[self.bouton("voir_reponse", "Voir la réponse", ROUGE)])

    def voir_reponse(self):
        self.montrer(reponse=self.la_question.reponse)
        self.choix_gagnants()


class ImageFloue(EcranJeu):
    """Une image très floue qui se précise pendant 30 secondes."""

    GENRE, TITRE, DUREE = "image", "Image floue", images_mystere.DUREE
    PAS = 250

    def __init__(self, participants, tous, pot, fichier):
        super().__init__(participants, tous, pot)
        self.nette = images_mystere.preparer(fichier, 900, 620)
        self.nom = images_mystere.nom_reponse(fichier)
        self._version = 0
        self.montrer(consigne="Qui ou quoi se cache là-dessous ?",
                     boutons=[self.bouton("commencer", "Commencer")])
        self._afficher(images_mystere.flouter(self.nette, 0))

    def _afficher(self, image):
        if pont().images:
            pont().images.floue = image
        self._version += 1
        self.montrer(image=f"image://noel/floue/{id(self)}-{self._version}")

    def battre(self):
        self._afficher(images_mystere.flouter(self.nette, (self.ecoule + self.PAS) / (self.DUREE * 1000)))
        super().battre()

    def temps_ecoule(self):
        self.montrer(phase="question", consigne="Temps écoulé ! Alors, qui a une idée ?",
                     boutons=[self.bouton("voir_reponse", "Dévoiler l'image", ROUGE)])

    def voir_reponse(self):
        self._afficher(self.nette)
        self.montrer(reponse=self.nom)
        self.choix_gagnants()


class QuizzEcran(EcranJeu):
    """Un morceau joué par Spotify ; la connexion se fait en arrière-plan."""

    GENRE, TITRE, DUREE = "musique", "Quizz musique", DUREE_MUSIQUE

    def __init__(self, participants, tous, pot, quizz_musique):
        super().__init__(participants, tous, pot)
        self.quizz_musique = quizz_musique
        self.resultat = []
        self.abandon = threading.Event()
        self.surveillance = QTimer(self)
        self.surveillance.timeout.connect(self.surveiller)
        self.montrer(consigne="Devinez le titre et/ou l'artiste",
                     boutons=[self.bouton("commencer", "Lancer la musique")])

    def commencer(self):
        sons.arreter_musique()
        self.montrer(phase="attente", consigne="Connexion à Spotify…", boutons=[])
        threading.Thread(target=self._lancer, daemon=True).start()
        self.surveillance.start(100)

    def _lancer(self):                  # fil séparé : aucun appel à Qt ici
        try:
            self.quizz_musique.choisir_piste_aleatoire()
            if not self.abandon.is_set():
                self.quizz_musique.lancer_piste()
            if self.abandon.is_set():
                self.quizz_musique.arreter()
            self.resultat.append(None)
        except Exception as erreur:
            self.resultat.append(str(erreur))

    def surveiller(self):
        if not self.resultat:
            return
        self.surveillance.stop()
        erreur = self.resultat.pop()
        if erreur is not None:
            self.montrer(phase="erreur", consigne=f"Spotify indisponible : {erreur}",
                         boutons=[self.bouton("commencer", "Réessayer", AMBRE),
                                  self.bouton("abandonner", "Annuler le jeu", GRIS)])
            return
        self.montrer(phase="cours", consigne="Écoutez bien…",
                     boutons=[self.bouton("voir_reponse", "Révéler la réponse", ROUGE)])
        self.decompte.start(self.PAS)

    def temps_ecoule(self):
        self.quizz_musique.arreter()
        self.montrer(phase="question", consigne="Temps écoulé !",
                     boutons=[self.bouton("voir_reponse", "Révéler la réponse", ROUGE)])

    def voir_reponse(self):
        self.decompte.stop()
        self.quizz_musique.arreter()
        sons.demarrer_musique()
        self.montrer(reponse=self.quizz_musique.obtenir_reponse())
        self.choix_gagnants()

    def nettoyer(self):
        self.abandon.set()
        self.surveillance.stop()
        self.quizz_musique.arreter()
        sons.demarrer_musique()
