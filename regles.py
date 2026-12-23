"""Règles du jeu, sans aucun affichage (issues de la branche « interface »)."""

import unicodedata

VOYELLES = "aeiouy"
JEUX_HASARD = ("blackjack", "5 dés", "bataille", "roue loto")
MINI_JEUX = ("quizz musique", "memory", "image floue", "calcul mental")


def simplifier(texte):
    """Minuscules, sans accents : « É » et « e » sont la même lettre."""
    texte = str(texte).casefold().replace("œ", "oe").replace("æ", "ae").replace("’", "'")
    decompose = unicodedata.normalize("NFD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def _sans_article(texte):
    texte = " ".join(simplifier(texte).replace("-", " ").strip(" .!?").split())
    for article in ("le ", "la ", "les ", "l'", "un ", "une ", "des "):
        if texte.startswith(article):
            return texte[len(article):]
    return texte


def bonne_reponse(saisie, reponse):
    return saisie is not None and _sans_article(saisie) == _sans_article(reponse)


def meme_phrase(saisie, phrase):
    def lettres(t):
        return "".join(c for c in simplifier(t) if c.isalnum())
    return saisie is not None and lettres(saisie) == lettres(phrase)


def lettre_valide(lettre, voyelle_autorisee):
    """Renvoie la lettre simplifiée, ou None si la saisie est refusée."""
    lettre = simplifier(str(lettre).strip())
    if len(lettre) != 1 or not "a" <= lettre <= "z":
        return None
    if lettre in VOYELLES and not voyelle_autorisee:
        return None
    return lettre


# niveau de difficulté : (libellé, points de la bonne réponse)
NIVEAUX = {
    "facile": ("Facile", 50),
    "intermediaire": ("Intermédiaire", 100),
    "difficile": ("Difficile", 200),
}
POINTS_LETTRE_QUESTION = 100        # par apparition de la lettre dans la phrase

# place : multiplicateur de la mise (les autres : 0)
GAINS_HASARD = (("premier", 4), ("deuxième", 2), ("troisième", 1.5))


def points_par_lettre(case, question_reussie):
    case = str(case).strip()
    if case == "question":
        return POINTS_LETTRE_QUESTION if question_reussie else 0
    if case in ("200", "150", "100", "50"):
        return int(case)
    return 0


class Enigme:
    """La phrase à deviner et les lettres déjà proposées."""

    def __init__(self, theme, phrase):
        self.theme = str(theme).strip()
        self.phrase = " ".join(str(phrase).split())
        self.proposees = []

    def proposer(self, lettre):
        """Révèle la lettre et renvoie le nombre de cases découvertes."""
        lettre = simplifier(lettre)
        if lettre.upper() in self.proposees:
            return 0
        self.proposees.append(lettre.upper())
        return sum(simplifier(c).count(lettre) > 0 for c in self.phrase)

    def visible(self, caractere):
        """La ponctuation est toujours visible."""
        if not caractere.isalnum():
            return True
        return any(lettre.upper() in self.proposees for lettre in simplifier(caractere))

    def toutes_consonnes_trouvees(self):
        """Renvoie True si toutes les consonnes de la phrase ont été proposées."""
        proposees = {lettre.upper() for lettre in self.proposees}
        for caractere in self.phrase:
            for lettre in simplifier(caractere):
                if lettre.isalpha() and lettre not in VOYELLES:
                    if lettre.upper() not in proposees:
                        return False
        return True
