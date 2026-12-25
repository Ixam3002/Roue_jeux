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
- `dessins.py`, `dessins_rigolos.py`, `decor_roue.py` : dessins PIL servis au QML par `images_qml.py`.
- `outils/captures.py DOSSIER [nom…]` : captures d'écran sans ouvrir de fenêtre.
- `donnees/` : banques en JSON (énigmes, questions, estimations) + historique des tirages.
- `image/`, `sons/` : ressources.

## Pièges
- Les tests ne doivent pas ouvrir de fenêtre : `QT_QPA_PLATFORM=offscreen` (fait par `tests/conftest.py`).
- `sauvegarde.json` (partie en cours) et `donnees/historique.json` sont ignorés par Git.
- Les identifiants Spotify sont lus dans `quizz_musique.py` (voir `CONFIGURATION_SPOTIFY.txt`).
- Ne pas nommer un composant QML comme un type Qt (`Sprite`, `Image`…) : le type Qt gagne.
- Particules (`ImageParticle`) : couleur à prémultiplier par `alpha`, sinon elles s'additionnent en blanc.
- Dans un script avec rendu accéléré, attendre avec `QEventLoop`, pas `QTest.qWait` (interblocage).
- Les farces des lutins (`Farces.qml`) ne modifient que l'affichage, jamais la partie.
