# La roue de Noël

Jeu de société : une roue, une énigme à deviner, des jeux de hasard et des mini-jeux.

## Lancer le jeu
```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```
Python 3.10 ou plus récent. La partie est sauvegardée à chaque tour (`sauvegarde.json`) : au
lancement, le jeu propose de la reprendre.

## Démarrer directement à une manche (test)
```
.venv/bin/python main.py --manche 3
.venv/bin/python main.py --manche 2 --joueurs Ana,Ben --score 1000
```
Pour lancer un seul jeu tout de suite (jeux de hasard : `blackjack`, `5 dés`, `bataille`, `estimation` ;
mini-jeux : `quizz musique`, `memory`, `image floue`, `souviens toi`) :
```
.venv/bin/python main.py --jeu "souviens toi"
.venv/bin/python main.py --jeu estimation --joueurs Ana,Ben
```
Pour voir une animation en boucle (à combiner avec `--manche` pour le décor) :
```
.venv/bin/python main.py --animation cheminee
.venv/bin/python main.py --animation train --manche 3
```
Passages : `traineau`, `ski`, `luge`, `ours`, `rennes`, `lapins`, `train`, `livreurs`, `famille`,
`boule`, `bataille`, `sapin`. Petites scènes :
`etoiles` (filantes), `cheminee`, `livraison` (manches 1 et 3), `fenetre`. Lutins : `cadeau`, `farce-score`, `farce-lettre`,
`farce-titre`, `farce-ampoules`, `farce-neige`. `toutes` lance une partie normale avec beaucoup d'animations.

Pas d'écran d'accueil et pas de sauvegarde dans ce mode. Par défaut : 3 joueurs à 500 points.

## Tests
```
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
.venv/bin/ruff check .
```

## Interface
QML (PySide6 6.9 ou plus). Souris ou clavier : espace pour lancer la roue, lettres et Entrée dans les
fenêtres, Échap pour annuler, F11 pour le plein écran (mémorisé ; `--fenetre` pour ouvrir
dans une fenêtre). Sans carte graphique, le jeu se passe de la 3D.

Captures d'écran sans ouvrir de fenêtre : `.venv/bin/python outils/captures.py DOSSIER`.

Polices : Fredoka (licence OFL) et Mountains of Christmas (licence Apache), dans `roue_noel/polices/`.

La fréquence des animations se règle dans le menu ♫ (aucune, rares, normales, fréquentes, festival) et reste
mémorisée.

## Manches
1. **Énigme** : cases de points par lettre (×2), questions de culture générale (100 / 200 / 300 points).
2. **Jeux de hasard** : blackjack, 5 dés, bataille, estimation (distance ou poids).
3. **Mini-jeux** : quizz musique, memory (10 formes, couleurs en option), souviens-toi, image floue.

Une proposition d'énigme fausse ou annulée coûte 100 points.

## Données (`donnees/`)
- `enigmes.json`, `questions.json`, `estimations.json` : à compléter à la main, le format se lit dans les fichiers.
- `historique.json` (ignoré par Git) : ce qui a déjà été tiré, pour ne rien répéter d'une partie à l'autre.

## Image floue
Le nom du fichier est la réponse. Dossier `image/` (et sous-dossiers). Pour télécharger d'autres images
depuis Wikipédia dans `image/internet/` : `.venv/bin/python outils/telecharger_images.py`.

## Spotify (quiz musique)
Voir `CONFIGURATION_SPOTIFY.txt` et `config_spotify.exemple.json`.
