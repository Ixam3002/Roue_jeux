import random

from openpyxl import load_workbook


def lecture_excel(file):
    classeur = load_workbook(file, data_only=True)
    feuille = classeur.active
    devinettes = {}
    for ligne in feuille.iter_rows(min_row=1, values_only=True):
        theme, phrase = ligne[0], ligne[1]
        if theme is not None and phrase is not None:
            devinettes.setdefault(str(theme).strip(), []).append(str(phrase).strip())
    return devinettes


MIN_LONGUEUR = 20
MAX_LONGUEUR = None  # ex. 60 pour limiter la longueur totale


def devinette_alea(banque, deja_jouees=(), min_longueur=MIN_LONGUEUR, max_longueur=MAX_LONGUEUR):
    """Un thème et une devinette au hasard selon des bornes de longueur, sans répéter."""
    toutes = [(t, p) for t, phrases in banque.items() for p in phrases]

    def dans_bornes(phrase):
        taille = len(phrase.strip())
        if taille < min_longueur:
            return False
        if max_longueur is not None and taille > max_longueur:
            return False
        return True

    valides = [(t, p) for t, p in toutes if dans_bornes(p)]
    pool = valides or toutes

    libres = [(t, p) for t, p in pool if p not in deja_jouees] or pool
    theme = random.choice(sorted({t for t, _ in libres}))
    return theme, random.choice([p for t, p in libres if t == theme])
