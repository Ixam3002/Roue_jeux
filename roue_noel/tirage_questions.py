import random

from openpyxl import load_workbook

from roue_noel.regles import simplifier


class Question_G:

    def __init__(self):
        self.Liste_Questions = {}           # numéro : [niveau, thème, question, réponse]
        self.Liste_Num_Question_Repondu = []

    def lecture_excel(self, file):
        """Colonnes : numéro, niveau, thème, question, réponse."""
        feuille = load_workbook(file, data_only=True).active
        for ligne in feuille.iter_rows(min_row=2, values_only=True):
            numero, niveau, theme, question, reponse = ligne[:5]
            if niveau is None or question is None or reponse is None:
                continue
            self.Liste_Questions[numero] = [
                simplifier(niveau).strip(), str(theme).strip().capitalize(),
                str(question).strip(), str(reponse).strip()]

    def tirage_question(self, niveau):
        """Renvoie (thème, question, réponse) pour le niveau demandé."""
        du_niveau = [n for n, q in self.Liste_Questions.items() if q[0] == niveau]
        libres = [n for n in du_niveau if n not in self.Liste_Num_Question_Repondu]
        if not libres:                      # niveau épuisé : on le recommence
            self.Liste_Num_Question_Repondu = [
                n for n in self.Liste_Num_Question_Repondu if n not in du_niveau]
            libres = du_niveau
        num = random.choice(libres)
        self.Liste_Num_Question_Repondu.append(num)
        return tuple(self.Liste_Questions[num][1:])
