"""Fenêtre QML de l'application."""

from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtGui import QSurfaceFormat, QWindow
from PySide6.QtQuick import QQuickView, QQuickWindow, QSGRendererInterface
from PySide6.QtQuick3D import QQuick3D

from roue_noel import geometrie3d, preferences  # noqa: F401  (geometrie3d déclare les volumes au QML)
from roue_noel.chemins import RACINE
from roue_noel.images_qml import ImagesNoel, curseur_moufle, curseur_sucre
from roue_noel.pont import Pont

QML = RACINE / "roue_noel" / "qml" / "Main.qml"


def preparer_3d() -> None:
    """À appeler après QGuiApplication et avant de créer la première fenêtre."""
    QSurfaceFormat.setDefaultFormat(QQuick3D.idealSurfaceFormat())


class FenetrePrincipale(QQuickView):
    def __init__(self, pont: Pont):
        super().__init__()
        self.pont = pont
        self.images = ImagesNoel()
        pont.images = self.images
        pont.curseurs = {False: curseur_sucre(), True: curseur_moufle()}
        pont.sans_3d = (QQuickWindow.graphicsApi() == QSGRendererInterface.GraphicsApi.Software
                        or QQuickWindow.sceneGraphBackend() == "software")
        self.setTitle("La roue de Noël")
        self.setResizeMode(QQuickView.SizeRootObjectToView)
        self.setMinimumWidth(420)
        self.setMinimumHeight(420)
        self.resize(1400, 800)
        self.engine().addImageProvider("noel", self.images)
        self.rootContext().setContextProperty("pont", pont)
        pont.pleinEcranDemande.connect(self.passer_plein_ecran)
        pont.definir_animations(preferences.lire()["animations"])
        pont.animationsReglees.connect(lambda niveau: preferences.modifier(animations=niveau))
        self.visibilityChanged.connect(
            lambda visibilite: pont.signaler_ecran(visibilite == QWindow.Visibility.FullScreen))
        self.closing.connect(lambda _evenement: pont.fermer())
        self.setSource(QUrl.fromLocalFile(str(QML)))
        if self.status() == QQuickView.Error:
            raise RuntimeError("\n".join(e.toString() for e in self.errors()))

    def afficher(self, plein_ecran: bool | None = None) -> None:
        """Ouvre la fenêtre ; sans précision, comme la dernière fois."""
        plein = preferences.lire()["plein_ecran"] if plein_ecran is None else plein_ecran
        if plein:
            self.showFullScreen()
        else:
            self.showMaximized()

    def passer_plein_ecran(self, plein: bool) -> None:
        self.afficher(plein)
        preferences.modifier(plein_ecran=plein)
