import random


def equilibrage_case(cases, compteur_cases_jeux, nb_tour, seuil_ecart=1):
    """
    Équilibre les cases de jeux sur la roue.
    Si le jeu le plus tiré a trop d'avance sur le moins tiré (écart > seuil_ecart),
    une seule de ses cases est remplacée par le jeu le moins tiré.
    """
    if not compteur_cases_jeux or nb_tour < 2:
        return list(cases)

    nouvelles_cases = list(cases)

    max_val = max(compteur_cases_jeux.values())
    min_val = min(compteur_cases_jeux.values())

    # On ne rééquilibre que si l'écart dépasse le seuil choisi
    if max_val - min_val > seuil_ecart:
        # En cas d'égalité sur le max ou le min, on tire au sort pour rester équitable
        jeux_trop_tires = [jeu for jeu, count in compteur_cases_jeux.items() if count == max_val]
        jeux_moins_tires = [jeu for jeu, count in compteur_cases_jeux.items() if count == min_val]

        jeu_a_remplacer = random.choice(jeux_trop_tires)
        jeu_a_ajouter = random.choice(jeux_moins_tires)

        # On récupère les positions du jeu trop tiré sur la roue
        indices_disponibles = [
            i for i, case in enumerate(nouvelles_cases)
            if case == jeu_a_remplacer
        ]

        # On remplace UNE case au maximum
        if indices_disponibles:
            index_choisi = random.choice(indices_disponibles)
            nouvelles_cases[index_choisi] = jeu_a_ajouter

    return nouvelles_cases