# La roue de Noël

## Lancer le jeu
```
pip install -r requirements.txt
python main.py
```
Python 3.9 ou plus récent.

## Spotify (quiz musique)
Les identifiants sont dans `config_spotify.json`, ignoré par Git. Ils étaient écrits
dans le code déposé sur GitHub : **régénérez le Client Secret** sur
developer.spotify.com/dashboard puis collez le nouveau dans ce fichier.
Le modèle vide est `config_spotify.exemple.json`.

## Origine des fichiers
« interface » = branche des règles ; « noël » = branche de l'interface de Noël.

| Fichier | Origine | Changement |
|---|---|---|
| joueur.py | interface | aucun (score de départ : 500) |
| calcul_mental.py | interface | aucun |
| Devinettes.xlsx, Questions.xlsx, musiques_deja_entendues.json | interface | aucun |
| devinette.py | interface | évite de rejouer une devinette |
| Tirage_questions.py | interface | recommence quand tout a été posé |
| quizz_musique.py | interface | identifiants sortis du code, chemins fixes |
| actions.py | interface | fenêtres Qt de Noël |
| mini_jeux.py | interface (interface_mini_jeux.py) | réécrit en Qt |
| dessins.py, parchemin.py | noël | aucun |
| roue.py | noël | aucun |
| decor_roue.py | noël (interface.py) | dessin de la roue isolé |
| interface.py | noël + interface | réécrit en Qt, avec la zone devinette |
| dialogues.py | noël | réécrit en Qt |
| main.py | interface | tours et manches, avec l'accueil de Noël |
| regles.py, outils_qt.py | nouveaux | règles sans affichage, outils Qt |

Non repris : test.py et les 5 questions d'exemple de la branche noël.

## Différences avec la branche « interface »
- La devinette est tirée au sort dans Devinettes.xlsx (au lieu de « maxime »).
- La manche 1 utilise ses vraies cases. Pour les cases de test : `MODE_TEST = True` dans main.py.
- Les lettres déjà proposées sont remises à zéro à chaque manche.
- Les accents sont ignorés (E révèle É) et la ponctuation est visible d'office.
- Une réponse est acceptée sans tenir compte des accents ni de l'article (« la », « une »…).
- Une saisie invalide est redemandée ; « Annuler » ne fait plus planter le jeu.
- Le gagnant d'un mini-jeu ou d'un classement se choisit avec un bouton.
- Au maximum 10 joueurs.

## Questions
Lues dans `Questions_niveaux.xlsx` (niveaux facile / intermédiaire / difficile : +50 / +100 / +200).
Chaque apparition de la lettre proposée ensuite vaut +100.

## Mini-jeu « Image floue »
Mettre les images dans le dossier `image` ; le nom du fichier est la réponse.
La durée et la force du flou se règlent en haut de `images_mystere.py`.
