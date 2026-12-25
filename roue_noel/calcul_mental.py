"""Génération des opérations du mini-jeu Calcul mental (sans divisions)."""

import random

NOMBRE_CALCULS = 40


def generer_calculs(nombre=NOMBRE_CALCULS, niveau=None):
    """Retourne une liste de tuples (operation_affichee, resultat), sans doublon.

    Les niveaux sont tirés au hasard si niveau vaut None : facile, moyen ou difficile.
    """
    calculs = {}
    while len(calculs) < nombre:
        difficulte = niveau or random.choice(("facile", "moyen", "difficile"))

        if difficulte == "facile":
            a, b = random.randint(2, 20), random.randint(2, 20)
        elif difficulte == "moyen":
            a, b = random.randint(10, 99), random.randint(2, 30)
        else:
            a, b = random.randint(20, 150), random.randint(5, 99)

        operation = random.choice(("+", "-", "×"))

        if operation == "+":
            calculs[f"{a} + {b}"] = a + b
        elif operation == "-":
            grand, petit = max(a, b), min(a, b)     # résultat positif
            calculs[f"{grand} - {petit}"] = grand - petit
        else:
            x, y = random.randint(2, 9), random.randint(2, 9)
            calculs[f"{x} × {y}"] = x * y

    return list(calculs.items())