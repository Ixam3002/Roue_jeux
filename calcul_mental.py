"""Génération des dix opérations du mini-jeu Calcul mental."""

import random


def generer_calculs(nombre=10, niveau=None):
    """Retourne une liste de tuples (operation_affichee, resultat).

    Les divisions sont toujours exactes. Les niveaux sont tirés au hasard
    si niveau vaut None : facile, moyen ou difficile.
    """
    calculs = []
    for _ in range(nombre):
        difficulte = niveau or random.choice(("facile", "moyen", "difficile"))

        if difficulte == "facile":
            a = random.randint(2, 20)
            b = random.randint(2, 20)
        elif difficulte == "moyen":
            a = random.randint(10, 99)
            b = random.randint(2, 30)
        else:
            a = random.randint(20, 150)
            b = random.randint(5, 99)

        operation = random.choice(("+", "-", "×", "÷"))

        if operation == "+":
            resultat = a + b
            expression = f"{a} + {b}"
        elif operation == "-":
            # Résultat positif pour garder des calculs accessibles.
            grand, petit = max(a, b), min(a, b)
            resultat = grand - petit
            expression = f"{grand} - {petit}"
        elif operation == "×":
            resultat = a * b
            expression = f"{a} × {b}"
        else:
            diviseur = random.randint(2, 20 if difficulte == "facile" else 30)
            quotient = random.randint(2, 20 if difficulte == "facile" else 50)
            dividende = diviseur * quotient
            resultat = quotient
            expression = f"{dividende} ÷ {diviseur}"

        calculs.append((expression, resultat))

    return calculs
