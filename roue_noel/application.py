"""Fenêtre QML de l'application."""

from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtQuick import QQuickView
from PySide6.QtQuick3D import QQuick3D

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
        self.curseurs = {False: curseur_sucre(), True: curseur_moufle()}
        self.setTitle("La roue de Noël")
        self.setResizeMode(QQuickView.SizeRootObjectToView)
        self.setMinimumWidth(420)
        self.setMinimumHeight(420)
        self.resize(1400, 800)
        self.setCursor(self.curseurs[False])
        self.engine().addImageProvider("noel", self.images)
        self.rootContext().setContextProperty("pont", pont)
        pont.survolChange.connect(lambda actif: self.setCursor(self.curseurs[actif]))
        self.closing.connect(lambda _evenement: pont.fermer())
        self.setSource(QUrl.fromLocalFile(str(QML)))
        if self.status() == QQuickView.Error:
            raise RuntimeError("\n".join(e.toString() for e in self.errors()))
