# La roue de Noël

Jeu de société en Python / PySide6 : une roue, une énigme à deviner, des jeux de hasard et des mini-jeux.

## Commandes
- Installation : `python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
- Lancer : `.venv/bin/python main.py`
- Tests : `.venv/bin/pytest` (Qt en `offscreen`, aucune fenêtre ne s'ouvre)
- Lint : `.venv/bin/ruff check .`

## Architecture
- `main.py` : point d'entrée.
- `roue_noel/` : le code. Logique pure (sans Qt) : `regles`, `joueur`, `enigmes`, `questions`, `tirage`,
  `sauvegarde`, `estimation`, `souviens_toi`, `memory_logique`, `images_mystere`. Interface Qt : `interface`,
  `dialogues`, `mini_jeux`, `personnages`, `actions`, `jeu`.
- `donnees/` : banques en JSON (énigmes, questions, estimations) + historique des tirages.
- `image/`, `sons/` : ressources.

## Pièges
- Les tests ne doivent pas ouvrir de fenêtre : `QT_QPA_PLATFORM=offscreen` (fait par `tests/conftest.py`).
- `sauvegarde.json` (partie en cours) et `donnees/historique.json` sont ignorés par Git.
- Les identifiants Spotify sont lus dans `quizz_musique.py` (voir `CONFIGURATION_SPOTIFY.txt`).
