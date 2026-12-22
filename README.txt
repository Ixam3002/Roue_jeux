# Roue de la Fortune

## Lancement
Python 3 et Tkinter sont nécessaires. Tkinter est généralement inclus avec Python.
Depuis ce dossier, lancez :

    python main.py

## Fichiers
- main.py : démarrage, manches et coordination.
- interface.py : interface Tkinter et dessin.
- roue.py : animation, jauge et calcul de la case.
- joueur.py : joueurs et scores.
- actions.py : conséquences des cases.

## Personnalisation
- Modifiez la liste `CASES` dans `main.py` pour changer les cases.
- Modifiez `QUESTIONS` dans `actions.py` pour changer les questions.
- La bonne réponse à une question rapporte 100 points par défaut
  (`valeur_question` dans `main.py` lors de la création de GestionActions).

## Règles actuellement programmées
- Case numérique : ajoute cette valeur au score.
- question : pose une question de la liste et rapporte 100 points si la réponse est exacte.
- passe : aucun point.
- echange : permet d'échanger son score avec celui d'un autre joueur.
- voyelle ou consonne : demande une lettre et indique sa catégorie.
- Après chaque lancer, le tour passe au joueur suivant.
