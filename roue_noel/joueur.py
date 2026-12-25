"""Gestion des joueurs et de leurs scores."""


class Joueur:
    def __init__(self, nom: str):
        self.nom = nom.strip()
        self.score = 0

    def ajouter_points(self, points: int) -> None:
        self.score += points

    def retirer_points(self, points: int) -> None:
        self.score = max(0, self.score - points)


class GestionJoueurs:
    def __init__(self, noms):
        noms_valides = [nom.strip() for nom in noms if nom.strip()]
        if not noms_valides:
            raise ValueError("Il faut au moins un joueur.")
        self.joueurs = [Joueur(nom) for nom in noms_valides]
        self.index_actuel = 0

    @property
    def actuel(self) -> Joueur:
        return self.joueurs[self.index_actuel]

    def joueur_suivant(self) -> Joueur:
        self.index_actuel = (self.index_actuel + 1) % len(self.joueurs)
        return self.actuel

    def echanger_scores(self, index_a: int, index_b: int) -> None:
        self.joueurs[index_a].score, self.joueurs[index_b].score = (
            self.joueurs[index_b].score,
            self.joueurs[index_a].score,
        )

    def classement(self):
        return sorted(self.joueurs, key=lambda joueur: joueur.score, reverse=True)

    def etat(self) -> dict:
        return {"joueurs": [{"nom": j.nom, "score": j.score} for j in self.joueurs],
                "index_actuel": self.index_actuel}

    @classmethod
    def depuis_etat(cls, etat: dict) -> "GestionJoueurs":
        """Reconstruit les joueurs (ordre, scores, joueur courant) d'une partie sauvegardée."""
        gestion = cls([j["nom"] for j in etat["joueurs"]])
        for joueur, donnees in zip(gestion.joueurs, etat["joueurs"]):
            joueur.score = donnees["score"]
        gestion.index_actuel = etat.get("index_actuel", 0) % len(gestion.joueurs)
        return gestion
