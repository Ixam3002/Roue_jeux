import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")       # les tests n'exigent pas de carte graphique
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402

from roue_noel import pont as module_pont  # noqa: E402
from roue_noel.lecture_sons import sons  # noqa: E402


@pytest.fixture(scope="session")
def app():
    application = QGuiApplication.instance() or QGuiApplication([])
    sons.actif = False
    return application


@pytest.fixture
def pont(app, monkeypatch):
    """Un pont neuf pour chaque test."""
    monkeypatch.setattr(module_pont, "_pont", module_pont.Pont())
    return module_pont.pont()


@pytest.fixture(autouse=True)
def pas_de_spotify(monkeypatch):
    """Aucun accès réseau ni navigateur pendant les tests."""
    def refuse(self):
        raise RuntimeError("Spotify désactivé dans les tests")
    monkeypatch.setattr("roue_noel.quizz_musique.QuizzMusique.choisir_piste_aleatoire", refuse)
