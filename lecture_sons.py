"""Lecture audio en Qt : musique de fond en boucle et effets sonores MP3."""

from pathlib import Path

from PySide6.QtCore import QCoreApplication, QObject, QTimer, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
)

DOSSIER_SONS = Path(__file__).resolve().parent / "sons"
MUSIQUE_FOND = "chansons_noel_instrumentales.mp3"

EFFETS = {
    "musique_fond": MUSIQUE_FOND,
    "tourner_roue": "tourner_roue.mp3",
    "grelot_rennes": "grelot_rennes.mp3",
    "pere_noel": "pere_noel.mp3",
    "bravo": "bravo.mp3",
    "enigme_trouvee" : "enigme_trouvee.mp3",
    "debut_manche" : "debut_manche.mp3",
    "traineau_qui_passe" : "traineau_qui_passe.mp3",
    "etoile_filante" : "son_etoile_filante.mp3",
    "perdu" : "perdu.mp3",
    "chargement" : "loading_sound_effect_2.mp3"
}


class LecteurSons(QObject):
    """Gère une musique de fond en boucle et des effets sonores ponctuels."""

    def __init__(self, parent=None, dossier_sons=DOSSIER_SONS,
                 volume_musique=0.45, volume_effets=0.5, nb_canaux=6):
        super().__init__(parent)
        self.dossier_sons = Path(dossier_sons)
        self.actif = True
        self._volume_musique = float(volume_musique)
        self._volume_effets = float(volume_effets)
        self._nb_canaux = max(1, int(nb_canaux))

        self._initialise = False
        self._musique = None
        self._musique_out = None
        self._canaux = []
        self._index_canal = 0
        self._lecteurs_effets = {}      # dernier lecteur utilisé par chaque effet

    def _assurer_initialise(self):
        if self._initialise:
            return True
        if QCoreApplication.instance() is None:
            return False

        self._musique_out = QAudioOutput(self)
        self._musique_out.setVolume(self._volume_musique)
        self._musique = QMediaPlayer(self)
        self._musique.setAudioOutput(self._musique_out)
        self._musique.setLoops(QMediaPlayer.Infinite)

        self._canaux = []
        for _ in range(self._nb_canaux):
            sortie = QAudioOutput(self)
            sortie.setVolume(self._volume_effets)
            lecteur = QMediaPlayer(self)
            lecteur.setAudioOutput(sortie)
            self._canaux.append((lecteur, sortie))

        self._initialise = True
        return True

    def _chemin(self, nom_ou_cle):
        fichier = EFFETS.get(nom_ou_cle, nom_ou_cle)
        chemin = Path(fichier)
        if not chemin.is_absolute():
            chemin = self.dossier_sons / chemin
        return chemin if chemin.exists() else None

    def demarrer_musique(self, fichier=MUSIQUE_FOND):
        if not self.actif or not self._assurer_initialise():
            return
        chemin = self._chemin(fichier)
        if chemin is None:
            return
        url = QUrl.fromLocalFile(str(chemin))
        if self._musique.source() != url:
            self._musique.setSource(url)
        if self._musique.playbackState() != QMediaPlayer.PlayingState:
            self._musique.play()

    def mettre_en_pause_musique(self):
        """Met la musique de fond en pause, sans perdre la position."""
        if self._musique is not None and self._musique.playbackState() == QMediaPlayer.PlayingState:
            self._musique.pause()

    def reprendre_musique(self):
        """Reprend la musique de fond là où elle s'était arrêtée."""
        if (self.actif and self._musique is not None
                and self._musique.playbackState() == QMediaPlayer.PausedState):
            self._musique.play()

    def arreter_musique(self):
        if self._musique is not None:
            self._musique.stop()

    def jouer_effet(self, nom_ou_cle, cooldown_ms=0, delai_ms=0, facteur_reduction_son = 1.0):
        """Joue un effet sonore (clé d'EFFETS ou nom de fichier MP3)."""
        if not self.actif or not self._assurer_initialise():
            return
        if delai_ms and delai_ms > 0:
            QTimer.singleShot(
                int(delai_ms),
                lambda n=nom_ou_cle, c=cooldown_ms: self.jouer_effet(n, cooldown_ms=c, delai_ms=0),
            )
            return
        chemin = self._chemin(nom_ou_cle)
        if chemin is None:
            return

        lecteur, sortie = self._canaux[self._index_canal]
        self._index_canal = (self._index_canal + 1) % len(self._canaux)
        self._lecteurs_effets[nom_ou_cle] = lecteur
        sortie.setVolume(0.95 if nom_ou_cle == "pere_noel" else self._volume_effets * facteur_reduction_son)
        lecteur.stop()
        lecteur.setSource(QUrl.fromLocalFile(str(chemin)))
        lecteur.play()

    def arreter_effet(self, nom_ou_cle):
        """Coupe un effet sonore en cours si possible."""
        lecteur = self._lecteurs_effets.pop(nom_ou_cle, None)
        # le canal a pu être réutilisé entre-temps par un autre son : on vérifie
        if lecteur is not None and lecteur.source() == QUrl.fromLocalFile(str(self._chemin(nom_ou_cle))):
            lecteur.stop()

    def set_volumes(self, musique=None, effets=None):
        if musique is not None:
            self._volume_musique = max(0.0, min(1.0, float(musique)))
            if self._musique_out is not None:
                self._musique_out.setVolume(self._volume_musique)
        if effets is not None:
            self._volume_effets = max(0.0, min(1.0, float(effets)))
            for _lecteur, sortie in self._canaux:
                sortie.setVolume(self._volume_effets)


sons = LecteurSons()

class FenetreVolume(QDialog):
    """Fenêtre de réglage du volume pour une instance de LecteurSons."""

    def __init__(self, son, parent=None):
        super().__init__(parent)
        self.son = son
        self.setWindowTitle("Réglages du son")
        self.setMinimumWidth(340)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Case couper / réactiver tout l'audio
        self.case_actif = QCheckBox("Activer le son")
        self.case_actif.setChecked(bool(self.son.actif))
        self.case_actif.toggled.connect(self._basculer_actif)
        layout.addWidget(self.case_actif)

        # Volume de la musique
        vol_musique = int(round(self.son._volume_musique * 100))
        self.lbl_musique = QLabel(f"Musique de fond : {vol_musique} %")
        self.slider_musique = QSlider(Qt.Horizontal)
        self.slider_musique.setRange(0, 100)
        self.slider_musique.setValue(vol_musique)
        self.slider_musique.valueChanged.connect(self._changer_musique)
        layout.addWidget(self.lbl_musique)
        layout.addWidget(self.slider_musique)

        # Volume des effets sonores
        vol_effets = int(round(self.son._volume_effets * 100))
        self.lbl_effets = QLabel(f"Effets sonores : {vol_effets} %")
        self.slider_effets = QSlider(Qt.Horizontal)
        self.slider_effets.setRange(0, 100)
        self.slider_effets.setValue(vol_effets)
        self.slider_effets.valueChanged.connect(self._changer_effets)
        layout.addWidget(self.lbl_effets)
        layout.addWidget(self.slider_effets)

        # Bouton fermer
        ligne_bas = QHBoxLayout()
        ligne_bas.addStretch()
        btn_fermer = QPushButton("Fermer")
        btn_fermer.clicked.connect(self.accept)
        ligne_bas.addWidget(btn_fermer)
        layout.addLayout(ligne_bas)

    def _basculer_actif(self, coche):
        self.son.actif = coche
        if not coche:
            self.son.arreter_musique()
        else:
            self.son.demarrer_musique()

    def _changer_musique(self, valeur):
        self.lbl_musique.setText(f"Musique de fond : {valeur} %")
        self.son.set_volumes(musique=valeur / 100.0)

    def _changer_effets(self, valeur):
        self.lbl_effets.setText(f"Effets sonores : {valeur} %")
        self.son.set_volumes(effets=valeur / 100.0)


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    sons.demarrer_musique()
    sons.jouer_effet("grelot_rennes")
    sys.exit(app.exec())