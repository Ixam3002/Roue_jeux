# Améliorations de l'interface (UI / UX)

## Socle QML
- [x] Pont Python ↔ QML (`pont.py`) : la logique du jeu ne connaît plus les widgets
- [x] Fenêtre principale en QML, adaptée à toutes les tailles (paysage et portrait)
- [x] Toutes les fenêtres en QML : messages, choix, saisie, question, lettres, mises, participants, son
- [x] Accueil en QML (inscription des joueurs, reprise de partie)
- [x] Mini-jeux en QML : memory, souviens-toi, image floue, quizz musique
- [x] Suppression de l'ancienne interface QtWidgets

## Style et confort
- [x] Thème moderne : panneaux en verre givré, polices de Noël libres, couleurs homogènes
- [x] Couleurs de Noël : velours rouge, vert sapin, liseré sucre d'orge
- [x] Roue de Noël : couronne de sapin, textes lisibles sans décor, séparations en sucre d'orge
- [x] Tout au clavier : lettres, Entrée, Échap, espace pour lancer la roue
- [x] Scores animés, barre d'élan en dégradé, minuteur visuel
- [x] Grand pointeur de roue : une aiguille dorée au houx qui tressaute à chaque case
- [x] Grand curseur de souris de Noël (sucre d'orge, moufle sur les boutons)

## Animations 3D
- [x] Tirage de l'ordre : un cadeau 3D tremble, explose et dévoile les joueurs
- [x] Roue inclinée en perspective
- [x] Cartes du memory qui se retournent, fenêtres qui basculent à l'ouverture

## Décor vivant et surréaliste
- [x] Fumée qui sort des cheminées
- [x] Neige, étoiles, aurore boréale discrète
- [x] Pingouin sur une luge
- [x] Père Noël qui fait du ski
- [x] Lutins : jongleur de cadeaux, lutin en ballon sucre d'orge
- [x] Renne en skateboard, sapin qui court, dinde en parachute
- [x] Baleine volante en bonnet, soucoupe volante qui enlève un bonhomme de neige
- [x] Ours polaire avec un pingouin sur le dos
- [x] Un décor par manche : village, banquise, royaume des bonbons
- [x] Lutin accroché au traîneau ; cadeaux jetés d'où sortent des lutins farceurs (farces réparées toutes seules)
- [x] Animations rares : un seul figurant à la fois, longues pauses
- [x] Surprises au clic : maison qui tousse un lutin, personnages qui sautent

## Qualité
- [x] Tests du pont et de l'interface QML (chargement sans avertissement)
- [x] Captures d'écran générées et relues (`outils/captures.py`)
- [x] Repli correct sans carte graphique (pas de 3D, le jeu reste jouable)

## Deuxième passe
- [x] Plus rien ne bouge avec la souris
- [x] Énigme en grand, même avec beaucoup de lettres
- [x] Personnages refaits en figurines 3D animées (Père Noël, lutins, pingouins, rennes, ours, lapins, casse-noisette…)
- [x] Décors de manche en 3D : village, banquise, royaume des bonbons
- [x] Guirlande du haut retirée, jauge d'élan retirée du centre de la roue, roue remontée
- [x] Fenêtres : les personnages passent devant la neige
- [x] Curseur fiable, porté par chaque élément cliquable
- [x] Plein écran au lancement, avec bouton, F11 et choix mémorisé
- [x] Petites scènes : le Père Noël entre dans une maison et ressort par la cheminée, lutin livreur, lutin à la fenêtre
- [x] Nouveaux passages : petit train, lutins au cadeau géant, famille de pingouins
- [x] Lutins farceurs mis en scène (surgissent, guettent, sautillent, agissent, rient, réparent), en salopette
- [x] Énigme visible pendant la proposition, la saisie de la phrase et le choix d'une lettre
- [x] Fréquence des animations réglable (menu ♫) ; `--animation NOM` joue une animation en boucle
- [x] Même curseur partout, y compris hors des fenêtres

## Troisième passe : animations réalistes et en profondeur
- [x] Corps articulés (genoux, coudes, buste, tête), visages expressifs, bonnets et écharpes qui flottent
- [x] Traîneau venu de l'horizon, avec le « Ho ho ho » du Père Noël
- [x] Ski : descente depuis la colline, virages, dérapage, puis les skis repartent tout seuls
- [x] Luge : plus de saut ; passager éjecté dans le virage puis ramassé au passage
- [x] Ours : se dandine, s'assoit, bâille, se gratte, éternue et expédie son pingouin
- [x] Rennes, lapins, train, livreurs et famille arrivent aussi du fond, chacun avec son gag
- [x] Plus de silhouette au milieu de l'écran à l'apparition ; trois pistes d'arrivée tirées au hasard, traîneau des deux côtés
- [x] Lutins farceurs : arrivent de l'horizon, courent, bondissent, ratent leur coup, saluent et repartent au loin
- [x] Trois numéros de lutins : la boule de neige qui l'emporte, la bataille de boules de neige, le sapin qui s'enfuit
- [x] Étoiles filantes dans le ciel, avec leur son
- [x] Sons des animations : saut, éternuement, casse, boule de neige, cadeau qui s'ouvre, train
- [x] Train : roues des deux côtés
