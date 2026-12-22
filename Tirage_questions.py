
import random
from openpyxl import load_workbook

# Chargement de la banque de questions

file = "Questions.xlsx"

class Question_G:

    def __init__(self):
        self.Liste_Questions = {}
        self.Liste_Num_Question_Repondu = []
        self.nombre_question = 0

    def lecture_excel(self, file):
        classeur = load_workbook(file, data_only=True)
        feuille = classeur.active


        for ligne in feuille.iter_rows(min_row=2, values_only=True):
            numero = ligne[0]
            theme = ligne[1]
            question = ligne[2]
            reponse = ligne[3]

            self.Liste_Questions[numero] = [theme, question, reponse]
            self.nombre_question += 1

    def tirage_question(self):

        questions_disponibles = [
            num for num in self.Liste_Questions
            if num not in self.Liste_Num_Question_Repondu
        ]

        if not questions_disponibles:
            return None

        num = random.choice(questions_disponibles)

        self.Liste_Num_Question_Repondu.append(num)

        return self.Liste_Questions[num]

if __name__ == "__main__":
    file = "Questions.xlsx"
    question_gen = Question_G()
    question_gen.lecture_excel(file)
    print(question_gen.tirage_question())
