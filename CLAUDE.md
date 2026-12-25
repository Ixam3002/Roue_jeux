# La roue de Noël

Jeu de société en Python / PySide6 : une roue, une énigme à deviner, des jeux de hasard et des mini-jeux.

## Commandes
- Installation : `python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
- Lancer : `.venv/bin/python main.py`
- Tests : `.venv/bin/pytest` (Qt en `offscreen`, aucune fenêtre ne s'ouvre)
- Lint : `.venv/bin/ruff check .`

## Architecture
- `main.py` : point d'entrée.
- `roue_noel/` : le code. Logique sans affichage : `regles`, `joueur`, `enigmes`, `questions`, `tirage`,
  `sauvegarde`, `estimation`, `souviens_toi`, `memory_logique`, `images_mystere`, `jeu`, `actions`.
- `roue_noel/pont.py` : seul lien Python ↔ QML (propriétés `pont.xxx`, slots). `pont().demander()` ouvre une
  fenêtre et attend la réponse sans figer l'interface ; `dialogues.py` l'utilise, `interface.py` publie l'état.
- `roue_noel/mini_jeux.py` : déroulement des mini-jeux (dictionnaire `etat` lu par `qml/EcranJeu.qml`).
- `roue_noel/qml/` : l'interface. `Main.qml` assemble ; tailles en unités `Theme.u`.
- `roue_noel/qml/monde/` : la 3D (Qt Quick 3D). `Monde.qml` (décor), `Passages.qml` (le traîneau, devant les
  panneaux), `Sol.qml` et `Numero*.qml` (numéros au sol, simulés pas à pas par `avancer(dt)` sur les
  trajectoires de `trajet.js`, trois pistes au choix), `poses.js` (mouvements des lutins, partagés par
  `Lutin.qml` et `Figurine.qml`), `Figurine.qml` (un personnage dans l'interface), `Perso.qml` (toutes les figurines debout).
- `geometrie3d.py` : volumes `Revolution`, `Tube` et `Bloc` pour le QML (`import Noel3D`).
- `decor_roue.py`, `pinceau.py` (PIL) et `personnages.py` (secours sans 3D) : images servies par `images_qml.py`.
- `outils/captures.py DOSSIER [nom…]` : captures d'écran sans ouvrir de fenêtre.
- `donnees/` : banques en JSON (énigmes, questions, estimations) + historique des tirages.
- `image/`, `sons/` : ressources.

## Pièges
- Les tests ne doivent pas ouvrir de fenêtre : `QT_QPA_PLATFORM=offscreen` (fait par `tests/conftest.py`).
- `sauvegarde.json` (partie en cours) et `donnees/historique.json` sont ignorés par Git.
- Les identifiants Spotify sont lus dans `quizz_musique.py` (voir `CONFIGURATION_SPOTIFY.txt`).
- Ne pas nommer un composant QML comme un type Qt (`Sprite`, `Image`…) : le type Qt gagne.
- Dans un script avec rendu accéléré, attendre avec `QEventLoop`, pas `QTest.qWait` (interblocage).
- Les farces des lutins (`Farces.qml`) ne modifient que l'affichage, jamais la partie.
- Un numéro doit être placé par `avancer()` dès `lancer()`, et ne se supprime qu'après son calcul (`Sol.qml`).
- Curseur : poser `Moufle {}` dans un élément cliquable, ne jamais appeler `window.setCursor`.
  Une `MouseArea` plein écran posée devant le reste masque ces curseurs : utiliser un `PointHandler`.
- Perspective : deux objets de même `x` mais de `z` différents ne sont pas alignés à l'écran (voir `visite()`).
