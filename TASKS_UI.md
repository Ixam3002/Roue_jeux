# Améliorations de l'interface (UI / UX)

## Socle QML
- [ ] Pont Python ↔ QML (`pont.py`) : la logique du jeu ne connaît plus les widgets
- [ ] Fenêtre principale en QML, adaptée à toutes les tailles (paysage et portrait)
- [ ] Toutes les fenêtres en QML : messages, choix, saisie, question, lettres, mises, participants, son
- [ ] Accueil en QML (inscription des joueurs, reprise de partie)
- [ ] Mini-jeux en QML : memory, souviens-toi, image floue, quizz musique
- [ ] Suppression de l'ancienne interface QtWidgets

## Style et confort
- [ ] Thème moderne : panneaux en verre givré, polices de Noël libres, couleurs homogènes
- [ ] Tout au clavier : lettres, Entrée, Échap, espace pour lancer la roue
- [ ] Scores animés, barre d'élan en dégradé, minuteur visuel
- [ ] Grand pointeur de roue : un bonhomme de neige dont la carotte montre la case et tressaute
- [ ] Grand curseur de souris de Noël (sucre d'orge, moufle sur les boutons)

## Animations 3D
- [ ] Tirage de l'ordre : un cadeau 3D tremble, explose et dévoile les joueurs
- [ ] Roue inclinée en perspective, décor en profondeur qui suit la souris
- [ ] Boules de Noël 3D suspendues qui tournent
- [ ] Cartes du memory qui se retournent, fenêtres qui basculent à l'ouverture

## Décor vivant et surréaliste
- [ ] Fumée qui sort des cheminées
- [ ] Neige, étoiles, aurore boréale, lune en bonnet de nuit
- [ ] Pingouin sur une luge
- [ ] Père Noël qui fait du ski
- [ ] Lutins : jongleur de cadeaux, lutin en ballon sucre d'orge
- [ ] Renne en skateboard, sapin qui court, dinde en parachute
- [ ] Baleine volante en bonnet, soucoupe volante qui enlève un bonhomme de neige
- [ ] Surprises au clic : maison qui tousse un lutin, lune qui ronfle, personnages qui sautent

## Qualité
- [ ] Tests du pont et de l'interface QML (chargement sans avertissement)
- [ ] Captures d'écran générées et relues (`outils/captures.py`)
- [ ] Repli correct sans carte graphique (pas de 3D, le jeu reste jouable)
