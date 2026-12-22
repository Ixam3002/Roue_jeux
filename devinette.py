import random
from openpyxl import load_workbook



def lecture_excel(file):
    classeur = load_workbook(file, data_only=True)
    feuille = classeur.active

    devinettes = {}

    for ligne in feuille.iter_rows(min_row=2, values_only=True):
        theme = ligne[0]
        phrase = ligne[1]

        if theme is not None and phrase is not None:
            if theme not in devinettes:
                devinettes[theme] = []

            devinettes[theme].append(phrase)

    return devinettes

def devinette_alea(banque):
    # Choisir un thème et une devinette au hasard
    theme = random.choice(list(banque.keys()))
    phrase = random.choice(banque[theme])

    return theme, phrase



if __name__ == "__main__":
    file = "Devinettes.xlsx"
    # Lecture du fichier Excel
    banque = lecture_excel(file)
    # Choisir un thème et une devinette au hasard
    theme = random.choice(list(banque.keys()))
    phrase = random.choice(banque[theme])

    print("Thème :", theme)
    print("Devinette :", phrase)

