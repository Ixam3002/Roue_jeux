"""Fenêtres du jeu : décrites ici, affichées par qml/Fenetre.qml (voir pont.py)."""

from __future__ import annotations

from roue_noel.couleurs import AMBRE, GRIS, ROUGE, SAPIN, couleur_joueur
from roue_noel.pont import pont

RETOUR = "retour"
DELTAS_MISE = (-50, -10, 10, 20, 50, 100)
NB_JOUEURS_MAX = 10

__all__ = ["AMBRE", "GRIS", "RETOUR", "ROUGE", "SAPIN", "Dialogue", "Message", "demander_joueurs"]


def _boutons(options) -> list[dict]:
    """[(libellé, valeur[, couleur])] → description pour le QML (les valeurs restent en Python)."""
    return [{"libelle": libelle, "couleur": reste[0] if reste else (SAPIN if i == 0 else ROUGE)}
            for i, (libelle, _valeur, *reste) in enumerate(options)]


def _demander(genre, titre, texte="", image="cadeau", **details) -> dict | None:
    return pont().demander({"genre": genre, "titre": titre, "texte": texte, "image": image, **details})


class Message:
    """Une annonce avec un seul bouton."""

    @staticmethod
    def afficher(titre, texte, image="renne", couleur=ROUGE, fete=0):
        if fete:
            pont().fete.emit(fete)
        _demander("choix", titre, texte, image, accent=couleur,
                  boutons=_boutons([("Continuer", True)]))


class Dialogue:
    """Une fenêtre qui attend une réponse du joueur."""

    @staticmethod
    def choix(titre, texte, options, image="lapin", delai=0, defaut=None, enigme=False):
        """options = [(libellé, valeur[, couleur]), …]. Renvoie la valeur choisie, ou None (Échap).
        Avec `delai` (secondes), `defaut` est choisi tout seul à la fin du compte à rebours.
        `enigme` : la fenêtre se met de côté pour laisser l'énigme visible."""
        reponse = _demander("choix", titre, texte, image, boutons=_boutons(options), delai=delai,
                            enigme=enigme)
        if reponse is None:
            return None
        if reponse.get("delai"):
            return defaut
        return options[int(reponse["bouton"])][1]

    @staticmethod
    def oui_non(titre, texte, image="cadeau", delai=0, enigme=False):
        """Oui / Non. Avec `delai`, « Non » est choisi automatiquement à la fin."""
        return bool(Dialogue.choix(titre, texte, [("Oui !", True), ("Non", False)], image,
                                   delai=delai, defaut=False, enigme=enigme))

    @staticmethod
    def saisie(titre, texte, image="bonhomme", enigme=False):
        """Renvoie le texte tapé, ou None si le joueur annule."""
        reponse = _demander("saisie", titre, texte, image, enigme=enigme,
                            boutons=_boutons([("Valider", True), ("Annuler", None, GRIS)]))
        return str(reponse["texte"]) if reponse and int(reponse["bouton"]) == 0 else None

    @staticmethod
    def question(titre, enonce, reponse, image="lutin"):
        """Question, puis réponse dans la même fenêtre. True si le joueur a bien répondu."""
        choix = None
        while choix is None:            # Échap ne ferme pas : il faut une décision
            choix = _demander("question", titre, enonce, image, reponse=reponse, boutons=_boutons(
                [("Réponse correcte", True), ("Réponse fausse", False)]))
        return int(choix["bouton"]) == 0

    @staticmethod
    def joueur(titre, texte, joueurs, tous, image="lapin", annuler="Annuler"):
        """Un bouton par joueur, à sa couleur. Renvoie le joueur ou None."""
        options = [(f"{j.nom} ({j.score:g})", j, couleur_joueur(tous.index(j))) for j in joueurs]
        return Dialogue.choix(titre, texte, options + [(annuler, None, GRIS)], image)

    @staticmethod
    def lettre(titre, texte, voyelle_autorisee, proposees=(), image="lapin"):
        """Alphabet cliquable (ou au clavier). Renvoie la lettre en minuscule, ou None."""
        reponse = _demander("lettre", titre, texte, image, enigme=True, voyelles=bool(voyelle_autorisee),
                            proposees=[p.upper() for p in proposees])
        return str(reponse["lettre"]).lower() if reponse else None

    @staticmethod
    def mise(titre, texte, score_max, image="cadeau", retour=False, depart=0):
        """Mise choisie (0 à score_max), RETOUR (vers le joueur précédent), ou None si annulé."""
        maximum = max(0, int(score_max))
        reponse = _demander("mise", titre, texte, image, maximum=maximum, retour=bool(retour),
                            depart=max(0, min(int(depart), maximum)), deltas=list(DELTAS_MISE))
        if reponse is None:
            return None
        if reponse.get("retour"):
            return RETOUR
        return max(0, min(int(reponse["mise"]), maximum))

    @staticmethod
    def participants(type_jeu, joueurs, cout):
        """Tout le monde est coché, sauf ceux qui n'ont pas assez de points. Liste (vide : annulé)."""
        reponse = _demander(
            "participants", f"Mini-jeu : {type_jeu}",
            f"Tout le monde participe : touchez ceux qui passent leur tour.\nParticipation : {cout} points.",
            "cadeau", joueurs=[{"nom": j.nom, "couleur": couleur_joueur(i), "possible": j.score >= cout}
                               for i, j in enumerate(joueurs)])
        if reponse is None:
            return []
        choisis = {int(i) for i in reponse["choisis"]}
        return [j for i, j in enumerate(joueurs) if i in choisis and j.score >= cout]

    @staticmethod
    def tirage(joueurs):
        """L'ordre de passage sort d'un cadeau qui explose."""
        _demander("tirage", "Qui ouvre le bal ?", joueurs=[
            {"nom": j.nom, "couleur": couleur_joueur(i)} for i, j in enumerate(joueurs)])


def demander_joueurs() -> list[str] | None:
    """Liste des prénoms, ou None si l'accueil est fermé."""
    reponse = _demander("accueil", "Qui joue ce soir ?", maximum=NB_JOUEURS_MAX)
    if reponse is None:
        return None
    noms = [str(n).strip() for n in reponse["noms"] if str(n).strip()]
    return noms[:NB_JOUEURS_MAX] or ["Joueur 1", "Joueur 2"]
