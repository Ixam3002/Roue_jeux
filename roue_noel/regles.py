"""Règles du jeu, sans aucun affichage (issues de la branche « interface »)."""

from __future__ import annotations

import unicodedata

VOYELLES = "aeiouy"
JEUX_HASARD = ("blackjack", "5 dés", "bataille", "estimation")
MINI_JEUX = ("quizz musique", "memory", "image floue", "souviens toi")

# Cases de la roue de chaque manche. Les nombres sont les points gagnés par lettre trouvée
# (doublés en manche 1 pour récompenser la manche de l'énigme).
CASES_MANCHES = {
    1: ["question", "echange", "200", "question", "400", "question",
        "100", "question", "passe", "300", "question",
        "100", "question", "200", "voyelle ou consonne"],
    2: ["blackjack", "echange", "5 dés", "200",
        "estimation", "100", "bataille", "150", "blackjack", "100",
        "5 dés", "200", "estimation", "voyelle ou consonne", "bataille"],
    3: ["quizz musique", "echange", "memory", "200",
        "image floue", "100", "souviens toi", "150", "quizz musique", "100",
        "memory", "200", "image floue", "voyelle ou consonne", "souviens toi"],
}

ANNONCES_MANCHE = {
    2: ("Manche 2 — Jeux de hasard",
        "Les jeux sont : blackjack, le meilleur des 5 dés, l'estimation, la bataille."),
    3: ("Manche 3 — Mini-jeux",
        "Les jeux sont : quizz musical, memory, souviens-toi, image floutée."),
}

# Points gagnés en trouvant l'énigme, par manche
BONUS_REPONSE = {1: 1000, 2: 500, 3: 500}
PENALITE_ENIGME = 100       # points perdus si la proposition est fausse ou annulée
POINTS_PAR_MANCHE = 100     # offerts à chaque joueur à la fin d'une manche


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
    "facile": ("Facile", 100),
    "intermediaire": ("Intermédiaire", 200),
    "difficile": ("Difficile", 300),
}
POINTS_LETTRE_QUESTION = 200        # par apparition de la lettre dans la phrase

# place : multiplicateur de la mise (les autres : 0)
GAINS_HASARD = (("premier", 4), ("deuxième", 2), ("troisième", 1.5))


def points_par_lettre(case, question_reussie):
    case = str(case).strip()
    if case == "question":
        return POINTS_LETTRE_QUESTION if question_reussie else 0
    if case.isdigit():
        return int(case)
    return 0


class Enigme:
    """La phrase à deviner et les lettres déjà proposées."""

    def __init__(self, theme, phrase, proposees=()):
        self.theme = str(theme).strip()
        self.phrase = " ".join(str(phrase).split())
        self.proposees = list(proposees)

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


def manche_suivante(numero: int) -> int | None:
    """Numéro de la manche suivante, ou None après la dernière."""
    return numero + 1 if numero + 1 in CASES_MANCHES else None
