"""Tests de la vraie interface QML : chargement, clics et touches (sans fenêtre visible)."""

import subprocess
import sys
from array import array
from pathlib import Path

import pytest
import shiboken6
from PySide6.QtCore import Q_ARG, QMetaObject, QPoint, Qt, QTimer, QtMsgType, qInstallMessageHandler
from PySide6.QtTest import QTest

from roue_noel import geometrie3d, mini_jeux, preferences
from roue_noel.application import FenetrePrincipale
from roue_noel.dialogues import Dialogue, demander_joueurs
from roue_noel.interface import Interface
from roue_noel.jeu import Jeu
from roue_noel.pont import FenetreFermee
from roue_noel.roue import Roue
from roue_noel.tirage import Historique


@pytest.fixture
def fenetre(pont):
    alertes = []

    def noter(genre, _contexte, message):
        if genre != QtMsgType.QtDebugMsg and "propagateSizeHints" not in message:
            alertes.append(message)
    ancien = qInstallMessageHandler(noter)
    vue = FenetrePrincipale(pont)
    vue.resize(1280, 720)
    vue.show()
    vue.rootObject().setProperty("anime", False)
    QTest.qWait(150)
    garde_fou = QTimer()                # un test bloqué échoue au lieu de tourner sans fin
    garde_fou.setSingleShot(True)
    garde_fou.timeout.connect(pont.fermer)
    garde_fou.start(15000)
    yield vue
    garde_fou.stop()
    shiboken6.delete(vue)
    qInstallMessageHandler(ancien)
    assert alertes == []            # aucun avertissement QML


def bientot(fenetre, *touches, texte="", delai=400):
    """Tape du texte puis des touches, une fois la fenêtre affichée."""
    def taper():
        for c in texte:
            QTest.keyClick(fenetre, c)
        for touche in touches:
            QTest.keyClick(fenetre, touche)
    QTimer.singleShot(delai, taper)


@pytest.fixture
def jeu(fenetre, monkeypatch):
    monkeypatch.setattr(Dialogue, "tirage", staticmethod(lambda joueurs: None))
    return Jeu(["Ana", "Ben"], historique=Historique(None), fichier_sauvegarde=None, score_depart=500)


def test_accueil_au_clavier(fenetre):
    def taper():
        for nom in ("zoe", "max", "zoe"):               # le doublon est refusé
            for c in nom:
                QTest.keyClick(fenetre, c)
            QTest.keyClick(fenetre, Qt.Key_Return)
        champ = fenetre.activeFocusItem()
        champ.setProperty("text", "")
        QTest.keyClick(fenetre, Qt.Key_Return)          # champ vide : on commence
    QTimer.singleShot(400, taper)
    assert demander_joueurs() == ["zoe", "max"]


def test_choix_au_clavier_et_echap(fenetre):
    bientot(fenetre, Qt.Key_2)
    assert Dialogue.choix("T", "?", [("A", "a"), ("B", "b"), ("C", "c")]) == "b"
    bientot(fenetre, Qt.Key_Escape)
    assert Dialogue.choix("T", "?", [("A", "a"), ("B", "b")]) is None


def test_minuteur_repond_non(fenetre):
    assert Dialogue.oui_non("Proposition", "?", delai=1) is False


def test_saisie_lettre_question_et_mise(fenetre):
    bientot(fenetre, Qt.Key_Return, texte="sapin")
    assert Dialogue.saisie("Saisie", "?") == "sapin"
    bientot(fenetre, texte="at")                        # voyelle interdite ignorée, puis consonne
    assert Dialogue.lettre("L", "?", False, ["S"]) == "t"
    bientot(fenetre, Qt.Key_Right, Qt.Key_Up, Qt.Key_Return)
    assert Dialogue.mise("M", "?", 100, depart=20) == 80
    bientot(fenetre, Qt.Key_Return)
    QTimer.singleShot(900, lambda: fenetre.pont.repondre(fenetre.pont.fenetre["numero"], {"bouton": 0}))
    assert Dialogue.question("Q", "Capitale ?", "Paris") is True


def test_tirage_se_termine(fenetre, pont):
    class J:
        nom = "Ana"
    QTimer.singleShot(300, lambda: QTest.keyClick(fenetre, Qt.Key_Space))    # abrège le suspense
    QTimer.singleShot(1200, lambda: QTest.keyClick(fenetre, Qt.Key_Return))
    Dialogue.tirage([J(), J()])
    assert not pont.fenetre


def test_roue_a_la_souris(fenetre, jeu, monkeypatch):
    """Maintenir puis relâcher la roue la fait tourner jusqu'à une case."""
    arrets = []
    monkeypatch.setattr(jeu.interface, "callback_manche", arrets.append)
    jeu.interface.roue.duree_freinage = 300
    QTest.qWait(200)
    centre = QPoint(280, 420)
    QTest.mousePress(fenetre, Qt.LeftButton, Qt.NoModifier, centre)
    QTest.qWait(250)
    assert fenetre.pont.elan > 0 and jeu.interface.roue.rotation_en_cours
    QTest.mouseRelease(fenetre, Qt.LeftButton, Qt.NoModifier, centre)
    QTest.qWait(900)
    assert len(arrets) == 1 and 0 <= arrets[0] < 15
    assert fenetre.pont.angle != 0 and not fenetre.pont.tourne


def test_espace_lance_la_roue_et_occupe_la_bloque(fenetre, jeu):
    jeu.interface.occupe = True
    QTest.keyPress(fenetre, Qt.Key_Space)
    assert not jeu.interface.roue.rotation_en_cours
    jeu.interface.occupe = False
    QTest.keyPress(fenetre, Qt.Key_Space)
    assert isinstance(jeu.interface.roue, Roue) and jeu.interface.roue.rotation_en_cours


@pytest.mark.parametrize("taille", [(1920, 1080), (820, 500), (600, 1000)])
def test_toutes_les_manches_a_toutes_les_tailles(fenetre, jeu, taille):
    fenetre.resize(*taille)
    for manche in (1, 2, 3):
        jeu.interface.afficher_tour(manche, 1)
        QTest.qWait(850)
        assert not fenetre.grabWindow().isNull()


def test_mini_jeu_complet_au_clavier(fenetre, jeu, monkeypatch):
    monkeypatch.setattr(mini_jeux.Memory, "PAS", 40)
    monkeypatch.setattr(mini_jeux.Memory, "DUREE", 1)
    joueurs = jeu.gestion_joueurs.joueurs
    memory = mini_jeux.Memory(joueurs, joueurs, 300)
    phases = []

    def suivre():                                       # agit à chaque nouvelle phase, comme un joueur
        phase = memory.etat["phase"]
        if phase in phases:
            return
        phases.append(phase)
        if phase in ("pret", "question"):
            QTest.keyClick(fenetre, Qt.Key_Return)      # Commencer, puis Voir la réponse
        elif phase == "reponse":
            memory.cliquer("joueur:1")
            memory.cliquer("valider")
    pilote = QTimer()
    pilote.timeout.connect(suivre)
    pilote.start(300)
    memory.exec()
    pilote.stop()
    assert phases == ["pret", "cours", "question", "reponse"]
    assert memory.gagnants == [joueurs[1]] and fenetre.pont.jeu == {}


def test_farces_ne_touchent_pas_a_la_partie(fenetre, jeu, pont):
    """Chaque lutin farceur dérègle l'affichage, puis tout revient ; la partie ne change jamais."""
    jeu.interface.reveler_phrase()
    avant = (pont.valeur("joueurs"), pont.valeur("enigme"), jeu.etat())
    racine = fenetre.rootObject()
    racine.setProperty("anime", True)
    for genre in ("score", "lettre", "titre", "ampoules"):
        QMetaObject.invokeMethod(racine, "lancerFarce", Qt.DirectConnection, Q_ARG("QVariant", genre))
    QTest.qWait(2300)
    assert racine.property("nbFarces") == 4
    QTimer.singleShot(500, lambda: pont.annuler(pont.fenetre["numero"]))
    Dialogue.choix("Une fenêtre", "s'ouvre", [("OK", 1)])           # les lutins détalent aussitôt
    racine.setProperty("anime", False)
    QTest.qWait(2200)
    assert racine.property("nbFarces") == 0
    assert (pont.valeur("joueurs"), pont.valeur("enigme"), jeu.etat()) == avant


def test_fermer_la_fenetre_debloque_la_partie(fenetre, pont):
    QTimer.singleShot(200, fenetre.close)
    with pytest.raises(FenetreFermee):
        Dialogue.choix("T", "?", [("A", 1)])


def test_curseurs_poses_par_element(fenetre, jeu):
    """La moufle est portée par les éléments cliquables eux-mêmes : elle ne peut pas rester coincée."""
    fleche, moufle = fenetre.pont.curseurs[False], fenetre.pont.curseurs[True]
    racine = fenetre.rootObject()
    assert racine.cursor().pixmap().size() == fleche.pixmap().size()
    moufles = [e for e in racine.findChildren(type(racine)) if "Moufle" in e.metaObject().className()]
    taille = moufle.pixmap().size()
    assert moufles and any(e.cursor().pixmap().size() == taille for e in moufles)
    jeu.interface.occupe = True                         # roue et bouton désactivés : plus de moufle dessus
    inactives = [e for e in moufles if not e.property("active")]
    assert len(inactives) >= 2 and all(e.cursor().pixmap().size() != taille for e in inactives)


def test_plein_ecran_memorise(fenetre, monkeypatch, tmp_path):
    fichier = tmp_path / "p.json"
    monkeypatch.setattr(preferences, "ecrire", lambda p, f=fichier: f.write_text(str(p)))
    fenetre.pont.basculerPleinEcran()
    QTest.qWait(100)
    assert fenetre.pont.pleinEcran and "True" in fichier.read_text()
    fenetre.pont.basculerPleinEcran()
    QTest.qWait(100)
    assert not fenetre.pont.pleinEcran and "False" in fichier.read_text()


def test_preferences(tmp_path):
    fichier = tmp_path / "p.json"
    assert preferences.lire(fichier) == preferences.DEFAUT
    preferences.ecrire({"plein_ecran": False}, fichier)
    assert preferences.lire(fichier) == {"plein_ecran": False}
    for casse in ("{", "[1]", '{"plein_ecran": "oui"}'):
        fichier.write_text(casse, encoding="utf-8")
        assert preferences.lire(fichier) == preferences.DEFAUT


@pytest.mark.parametrize("maillage", [
    geometrie3d.revolution(((0, 0), (40, 10), (30, 60), (0, 80)), True),
    geometrie3d.revolution(((40, 0), (40, 10), (0, 80)), False),
    geometrie3d.tube(((0, 0, 0), (0, 50, 0), (20, 80, 5)), 10, 4),
    geometrie3d.bloc(100, 60, 40, 8)], ids=["tour", "tour_aretes", "tube", "bloc"])
def test_volumes_fermes_et_bien_orientes(maillage):
    sommets, indices = array("f", maillage[0]), array("I", maillage[1])
    points = [sommets[i:i+3] for i in range(0, len(sommets), 6)]
    normales = [sommets[i+3:i+6] for i in range(0, len(sommets), 6)]
    assert len(indices) % 3 == 0 and max(indices) < len(points)
    assert all(abs(sum(c * c for c in n) - 1) < 1e-3 for n in normales)
    volume = 0
    for i in range(0, len(indices), 3):
        a, b, c = (points[k] for k in indices[i:i+3])
        volume += (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    assert volume > 0                                   # faces tournées vers l'extérieur


@pytest.mark.parametrize("noms", [("village", "traineau", "train", "ours"), ("banquise", "luge", "famille", "ski"),
                                  ("bonbons", "livreurs", "rennes", "lapins", "souviens")],
                         ids=["village", "banquise", "bonbons"])
def test_monde_3d(noms, tmp_path):
    """Le vrai rendu 3D, dans un processus à part, sans le moindre avertissement QML."""
    resultat = subprocess.run([sys.executable, "outils/captures.py", str(tmp_path), *noms], timeout=55,
                              cwd=Path(__file__).parent.parent, capture_output=True, text=True)
    if "RHI" in resultat.stderr or "OpenGL" in resultat.stderr:
        pytest.skip("pas de rendu OpenGL sur cette machine")
    assert "Aucun avertissement QML." in resultat.stdout, resultat.stdout + resultat.stderr
    assert all(list(tmp_path.glob(f"{nom}*.png")) for nom in noms)


def test_interface_ne_connait_pas_les_widgets():
    import roue_noel.interface as module
    assert "QtWidgets" not in open(module.__file__, encoding="utf-8").read() and Interface
