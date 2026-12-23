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


def devinette_alea(banque, deja_jouees=()):
    """Un thème et une devinette au hasard, sans répéter celles déjà jouées."""
    libres = [(t, p) for t, phrases in banque.items() for p in phrases if p not in deja_jouees]
    if not libres:
        libres = [(t, p) for t, phrases in banque.items() for p in phrases]
    theme = random.choice(sorted({t for t, _ in libres}))
    return theme, random.choice([p for t, p in libres if t == theme])
