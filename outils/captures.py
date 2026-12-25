"""Captures d'écran de l'interface, sans ouvrir de fenêtre (rendu accéléré hors écran).

Usage : .venv/bin/python outils/captures.py DOSSIER [nom…] [--taille 1600x900] [--logiciel]
"""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
analyseur.add_argument("dossier", type=Path)
analyseur.add_argument("noms", nargs="*")
analyseur.add_argument("--taille", default="1600x900")
analyseur.add_argument("--logiciel", action="store_true", help="sans carte graphique")
arguments = analyseur.parse_args()
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QUICK_BACKEND"] = "software" if arguments.logiciel else "rhi"
os.environ.setdefault("QSG_RHI_BACKEND", "opengl")

from PySide6.QtCore import Q_ARG, Q_RETURN_ARG, QEventLoop, QMetaObject, Qt, QTimer, qInstallMessageHandler  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402

from roue_noel import images_mystere, mini_jeux  # noqa: E402
from roue_noel.application import FenetrePrincipale, preparer_3d  # noqa: E402
from roue_noel.dialogues import Dialogue, Message, demander_joueurs  # noqa: E402
from roue_noel.jeu import Jeu  # noqa: E402
from roue_noel.lecture_sons import sons  # noqa: E402
from roue_noel.pont import pont  # noqa: E402
from roue_noel.tirage import Historique  # noqa: E402

messages = []
qInstallMessageHandler(lambda _t, _c, m: messages.append(m))
app = QGuiApplication([])
preparer_3d()
sons.actif = False
fenetre = FenetrePrincipale(pont())
largeur, hauteur = (int(v) for v in arguments.taille.split("x"))
fenetre.resize(largeur, hauteur)
fenetre.show()
racine = fenetre.rootObject()
racine.setProperty("anime", False)
arguments.dossier.mkdir(parents=True, exist_ok=True)


def attendre(ms):
    boucle = QEventLoop()
    QTimer.singleShot(ms, boucle.quit)
    boucle.exec()


def photo(nom):
    fenetre.grabWindow().save(str(arguments.dossier / f"{nom}.png"))
    print("capture :", nom)


def pendant(nom, action, *instants, avant=None):
    """Lance une action bloquante, la photographie aux instants donnés (ms), puis la termine."""
    if arguments.noms and nom not in arguments.noms:
        return
    for i, instant in enumerate(instants):
        QTimer.singleShot(instant, lambda i=i: photo(nom if len(instants) == 1 else f"{nom}_{i + 1}"))
    if avant:
        QTimer.singleShot(400, avant)
    QTimer.singleShot(instants[-1] + 150, pont().liberer)
    action()
    attendre(250)


def appeler(fonction, *valeurs):
    QMetaObject.invokeMethod(racine, fonction, Qt.DirectConnection, *(Q_ARG("QVariant", v) for v in valeurs))


class _Tirage:
    @staticmethod
    def muet(*_):
        return None


pendant("accueil", demander_joueurs, 1500)
tirage, Dialogue.tirage = Dialogue.tirage, _Tirage.muet
jeu = Jeu(["Ana", "Benjamin", "Chloé", "Mamie", "Papa"], historique=Historique(None), fichier_sauvegarde=None)
joueurs = jeu.gestion_joueurs.joueurs
for joueur, score in zip(joueurs, (450, 1200, 300, 40, 875)):
    joueur.score = score
for lettre in "esr":
    jeu.interface.reveler_lettre(lettre)
jeu.interface.actualiser_scores()

pendant("tirage", lambda: tirage(joueurs), 700, 2900, 3950, 4300, 7500)
for manche, nom in ((1, "village"), (2, "banquise"), (3, "bonbons")):
    if not arguments.noms or nom in arguments.noms:
        jeu.numero_manche = manche
        jeu.interface.changer_cases(jeu.cases[manche])
        jeu.interface.afficher_tour(manche, 4)
        jeu.interface.actualiser_jauge(0.62 if manche == 2 else 0)
        attendre(2600)
        appeler("lancerScene", "fenetre" if manche == 2 else "pere_noel")
        attendre(400)
        photo(nom)
if not arguments.noms or "farces" in arguments.noms:
    for genre in ("score", "lettre", "titre", "ampoules"):
        racine.setProperty("anime", True)
        appeler("lancerFarce", genre)
    attendre(3400)
    photo("farces")
    attendre(9500)
    photo("farces_reparees")
    racine.setProperty("anime", False)
NUMEROS = {"traineau": 8, "ski": 6, "luge": 8, "ours": 13, "rennes": 6, "lapins": 7, "train": 8, "livreurs": 15,
           "famille": 13, "boule": 6, "bataille": 6, "sapin": 9}               # nom : seconde intéressante
for numero, seconde in NUMEROS.items():
    if numero in arguments.noms:            # seulement sur demande
        appeler("lancerFigurant", numero, seconde)
        attendre(700)
        photo(numero)
if "apparitions" in arguments.noms:         # rien ne doit surgir à l'origine du décor (QSG_RENDER_LOOP=basic)
    def centre():
        image = fenetre.grabWindow()
        l, h = image.width(), image.height()
        return image.copy(int(l * 0.485), int(h * 0.81), int(l * 0.03), int(h * 0.1))
    def differe(a, b):                      # au-delà du grain des ombres
        return any(abs((a >> d & 255) - (b >> d & 255)) > 30 for d in (0, 8, 16))
    attendre(2500)                          # le décor est stable
    for numero in NUMEROS:
        avant = centre()
        points = [(x, y) for x in range(0, avant.width(), 2) for y in range(0, avant.height(), 2)]
        appeler("lancerFigurant", numero, 0)
        premieres = [centre() for _ in range(3)]
        ecarts = [sum(differe(avant.pixel(x, y), i.pixel(x, y)) for x, y in points) for i in premieres]
        surgi = max(ecarts) > len(points) * 0.03
        print("numéro", numero, "SURGIT AU CENTRE" if surgi else "discret", flush=True)
if "simulation" in arguments.noms:
    joues = []
    sons.jouer_effet = lambda nom, **_options: joues.append(nom)
    for numero in NUMEROS:
        fini = QMetaObject.invokeMethod(racine, "simulerNumero", Qt.DirectConnection, Q_RETURN_ARG("QVariant"),
                                        Q_ARG("QVariant", numero))
        print("numéro", numero, "terminé" if fini else "BLOQUÉ", "sons:" + ",".join(joues), flush=True)
        joues.clear()
for qui, instants in (("pere_noel", (8000, 12600, 17800)), ("lutin", (900, 4200))):
    if f"visite_{qui}" in arguments.noms:
        appeler("lancerScene", qui)
        passe = 0
        for i, instant in enumerate(instants, 1):
            attendre(instant - passe)
            passe = instant
            photo(f"visite_{qui}_{i}")
if "festival" in arguments.noms:
    pont().definir_animations(4)
    racine.setProperty("anime", True)
    for i in range(1, 5):
        attendre(5000)
        photo(f"festival_{i}")
    racine.setProperty("anime", False)
if "reglages" in arguments.noms:
    appeler("ouvrirReglages")
    attendre(700)
    photo("reglages")
pendant("question", lambda: Dialogue.choix("Question pour Ana", "Ana, choisis la difficulté :", [
    ("Facile (+100)", 1), ("Intermédiaire (+200)", 2, "#C2600C"), ("Difficile (+300)", 3)], "lutin"), 1100)
pendant("proposition", lambda: Dialogue.oui_non("Proposition", "Ana, veux-tu proposer la phrase ?", "lutin", 10, enigme=True), 3000)
pendant("saisie", lambda: Dialogue.saisie("La devinette", "Ana, quelle est la phrase ?", "lutin", enigme=True), 1100)
pendant("lettre", lambda: Dialogue.lettre("L'énigme", "Case 200 points par lettre.\nAna, clique sur une consonne :",
                                          False, ["E", "S", "R"]), 1100)
pendant("mise", lambda: Dialogue.mise("Blackjack", "Ana, ajuste ta mise.", 450, retour=True, depart=120), 1100)
pendant("participants", lambda: Dialogue.participants("memory", joueurs, 50), 1100)
pendant("podium", lambda: Message.afficher("Le podium", "Premier : Ana\nmise 50 × 4 = 200 points\n\n"
        "Deuxième : Benjamin\nmise 50 × 2 = 100 points\n\nTroisième : Papa\nmise 50 × 1.5 = 75 points",
        "troupeau", fete=2), 900)

memory = mini_jeux.Memory(joueurs, joueurs, 450)
pendant("memory", memory.exec, 2600, 4200, 6500, avant=lambda: (
    memory.commencer(), QTimer.singleShot(2500, lambda: (memory.decompte.stop(), memory.temps_ecoule())),
    QTimer.singleShot(4000, lambda: (memory.voir_reponse(), memory.cocher(joueurs[1])))))
scene = mini_jeux.SouvienToi(joueurs, joueurs, 450)
pendant("souviens", scene.exec, 2200, 5000, avant=lambda: (
    scene.commencer(), QTimer.singleShot(2500, lambda: (scene.decompte.stop(), scene.voir_reponse()))))
floue = mini_jeux.ImageFloue(joueurs, joueurs, 450, next(
    f for f in images_mystere.lister_images() if f.stem == "Taj Mahal"))
pendant("image", floue.exec, 3000, 5000, avant=lambda: (
    floue.commencer(), QTimer.singleShot(3000, lambda: (floue.decompte.stop(), floue.voir_reponse()))))

attendre(100)
print("\n".join(dict.fromkeys(m for m in messages if "propagateSizeHints" not in m)) or "Aucun avertissement QML.", flush=True)
os._exit(0)             # rendu hors écran : on ne s'attarde pas sur la destruction
