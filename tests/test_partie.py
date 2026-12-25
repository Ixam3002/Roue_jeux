"""Tests du déroulement de la partie : les fenêtres sont remplies par un « joueur automatique »."""

import pytest

from roue_noel import dialogues, mini_jeux, regles, sauvegarde
from roue_noel.couleurs import ETAPES_JAUGE, couleur_jauge
from roue_noel.dialogues import RETOUR, Dialogue, demander_joueurs
from roue_noel.jeu import Jeu
from roue_noel.tirage import Historique


class Automate:
    """Remplace pont.demander() : garde la trace des fenêtres et y répond."""

    def __init__(self):
        self.vues = []
        self.regles = []            # [(fragment de titre, réponse ou fonction(fenêtre))]
        self.mise = 50

    def sur(self, fragment, reponse):
        self.regles.append((fragment, reponse))

    def __call__(self, fenetre):
        self.vues.append(fenetre)
        for fragment, reponse in self.regles:
            if fragment in fenetre["titre"]:
                r = reponse(fenetre) if callable(reponse) else reponse
                if r != "defaut":
                    return r
        genre = fenetre["genre"]
        if genre == "mise":
            return {"mise": min(self.mise, fenetre["maximum"])}
        if genre == "lettre":
            return {"lettre": "S"}
        if genre == "saisie":
            return {"bouton": 0, "texte": "123"}
        if genre == "participants":
            return {"choisis": [i for i, j in enumerate(fenetre["joueurs"]) if j["possible"]]}
        return {"bouton": 0}

    @property
    def titres(self):
        return [v["titre"] for v in self.vues]


@pytest.fixture
def auto(pont, monkeypatch):
    automate = Automate()
    monkeypatch.setattr(pont, "demander", automate)
    return automate


@pytest.fixture
def jeux_joues(monkeypatch):
    """Les mini-jeux se jouent tout seuls : le premier participant gagne."""
    joues = []

    def exec_auto(self):
        joues.append(self)
        self.gagnants = [self.participants[0]]
    monkeypatch.setattr(mini_jeux.EcranJeu, "exec", exec_auto)
    return joues


@pytest.fixture
def jeu(auto, jeux_joues, tmp_path):
    return Jeu(["Ana", "Ben", "Chloé"], historique=Historique(tmp_path / "h.json"),
               fichier_sauvegarde=tmp_path / "s.json")


def riches(jeu, score=500):
    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = score


# ---------- état envoyé au QML ----------

def test_les_lettres_cachees_ne_sont_jamais_envoyees(jeu, pont):
    lettres = [c for mot in pont.valeur("enigme")["mots"] for c in mot]
    assert all(c["lettre"] == "" for c in lettres if not c["visible"])
    assert any(not c["visible"] for c in lettres)
    jeu.interface.reveler_phrase()
    assert all(c["visible"] for mot in pont.valeur("enigme")["mots"] for c in mot)


def test_scores_et_joueur_actif_envoyes(jeu, pont):
    riches(jeu, 320)
    jeu.interface.actualiser_scores()
    joueurs = pont.valeur("joueurs")
    assert [j["score"] for j in joueurs] == [320] * 3
    assert [j["actif"] for j in joueurs] == [True, False, False]


def test_jauge_progression_des_couleurs():
    couleurs = [couleur_jauge(x / 10) for x in range(11)]
    assert len(set(couleurs)) == 11
    assert couleurs[0] == ETAPES_JAUGE[0][1].lower() and couleurs[-1] == ETAPES_JAUGE[-1][1].lower()
    assert couleur_jauge(-1) == couleurs[0] and couleur_jauge(5) == couleurs[-1]


def test_la_roue_affichee_suit_les_cases_reequilibrees(jeu, pont):
    jeu.numero_manche = 2
    jeu.interface.reinitialiser_pour_manche(jeu.cases[2], jeu.enigme)
    avant = pont.valeur("imageRoue")
    jeu.compteurs[2].update({"blackjack": 9, "5 dés": 0})
    jeu.numero_tour = 6
    jeu.tour_suivant()
    assert jeu.interface.cases_texte == jeu.cases[2] and pont.valeur("imageRoue") != avant


# ---------- fenêtres ----------

def test_tirage_au_debut_seulement(jeu, auto):
    assert [v["genre"] for v in auto.vues] == ["tirage"]
    assert [j["nom"] for j in auto.vues[0]["joueurs"]] == [j.nom for j in jeu.gestion_joueurs.joueurs]


def test_oui_non_sans_reponse_vaut_non(auto):
    auto.sur("Proposition", {"delai": True})
    assert Dialogue.oui_non("Proposition", "?", delai=10) is False
    assert auto.vues[0]["delai"] == 10


def test_accueil(auto):
    auto.sur("Qui joue", {"noms": [" Zoé ", "", "Max"]})
    assert demander_joueurs() == ["Zoé", "Max"]
    auto.regles[:] = [("Qui joue", {"noms": []})]
    assert demander_joueurs() == ["Joueur 1", "Joueur 2"]
    auto.regles[:] = [("Qui joue", None)]
    assert demander_joueurs() is None


def test_mise_toujours_dans_les_bornes(auto):
    auto.sur("Mise", {"mise": 9999})
    assert Dialogue.mise("Mise", "", 300) == 300


def test_question_exige_une_decision(auto):
    reponses = iter([None, None, {"bouton": 1}])
    auto.sur("Q", lambda f: next(reponses))
    assert Dialogue.question("Q", "Capitale ?", "Paris") is False
    assert auto.vues[-1]["reponse"] == "Paris"


def test_participants_tous_coches_sauf_ceux_sans_points(jeu, auto):
    riches(jeu)
    jeu.gestion_joueurs.joueurs[1].score = 10
    joueurs = jeu.gestion_joueurs.joueurs
    assert Dialogue.participants("memory", joueurs, 50) == [joueurs[0], joueurs[2]]
    auto.sur("memory", {"choisis": [0, 1]})          # même si le QML renvoyait un joueur sans points
    assert Dialogue.participants("memory", joueurs, 50) == [joueurs[0]]


# ---------- cases ----------

def test_chaque_case_de_la_roue_s_execute(jeu, jeux_joues):
    for manche in (1, 2, 3):
        for index in range(len(jeu.cases[manche])):
            jeu.numero_manche = manche
            riches(jeu)
            auto_tour = jeu.numero_tour
            jeu.apres_rotation(index)
            assert not jeu.interface.occupe and jeu.numero_tour == auto_tour + 1
    assert {type(j).__name__ for j in jeux_joues} == {"Memory", "SouvienToi", "ImageFloue", "QuizzEcran"}


@pytest.mark.parametrize("case", regles.JEUX_HASARD + regles.MINI_JEUX)
def test_lancer_un_jeu_directement(jeu, auto, case):
    riches(jeu)
    jeu.lancer_case(case)
    assert not jeu.interface.occupe and len(auto.vues) > 1


def test_renoncer_a_choisir_une_lettre(jeu, auto):
    auto.sur("L'énigme", None)
    index = jeu.cases[1].index("200")
    jeu.apres_rotation(index)
    assert jeu.numero_tour == 2 and jeu.enigme.proposees == []


def test_question_bonne_reponse_donne_les_points(jeu, auto):
    auto.sur("Question pour", {"bouton": 2})
    joueur = jeu.gestion_joueurs.actuel
    assert jeu.actions._poser_question(joueur) is True and joueur.score == 300


def test_mises_avec_retour_en_arriere(jeu, auto):
    riches(jeu)
    departs = []
    reponses = iter([{"mise": 50}, {"retour": True}, {"mise": 60}, {"mise": 50}, {"mise": 50}])

    def miser(f):
        if f["genre"] != "mise":
            return "defaut"
        departs.append((f["depart"], f["retour"]))
        return next(reponses)
    auto.sur("Blackjack", miser)
    mises = jeu.actions._recueillir_mises("blackjack", jeu.gestion_joueurs.joueurs)
    assert list(mises.values()) == [60, 50, 50]
    assert departs[0] == (0, False) and departs[2] == (50, False)      # la première mise est conservée


def test_retour_depuis_la_confirmation_finale(jeu, auto):
    riches(jeu)
    mises = iter([50, 50, 50, 150])
    confirmations = iter([{"bouton": 1}, {"bouton": 0}])
    auto.sur("Blackjack", lambda f: {"mise": next(mises)} if f["genre"] == "mise" else next(confirmations))
    resultat = jeu.actions._recueillir_mises("blackjack", jeu.gestion_joueurs.joueurs)
    assert list(resultat.values()) == [50, 50, 150]
    assert RETOUR == dialogues.RETOUR


def test_estimation_classe_et_paie(jeu, auto):
    riches(jeu)
    jeu.actions.banque_estimations = [{"question": "Combien ?", "valeur": 100, "unite": "km",
                                       "categorie": "distance"}]
    saisies = iter(["1000", "99", "130"])
    auto.sur("Estimation", lambda f: {"bouton": 0, "texte": next(saisies)} if f["genre"] == "saisie" else "defaut")
    jeu.actions.jeux_hasard("estimation")
    assert [j.score for j in jeu.gestion_joueurs.joueurs] == [525, 650, 550]


def test_mini_jeu_gagnant_recoit_le_pot(jeu):
    riches(jeu)
    jeu.actions.mini_jeux("memory")
    assert [j.score for j in jeu.gestion_joueurs.joueurs] == [500 - 50 + 350, 450, 450]


def test_mini_jeu_abandonne_rembourse(jeu, monkeypatch):
    riches(jeu)
    monkeypatch.setattr(mini_jeux.EcranJeu, "exec", lambda self: None)
    jeu.actions.mini_jeux("souviens toi")
    assert [j.score for j in jeu.gestion_joueurs.joueurs] == [500] * 3


# ---------- manches ----------

def gagner(jeu, auto, choix):
    """Trouve l'énigme à chaque proposition ; `choix` : boutons successifs des fins de manche."""
    choix = iter(choix)
    auto.sur("La devinette", lambda f: {"bouton": 0, "texte": jeu.enigme.phrase})
    auto.sur("Fin de la manche", lambda f: {"bouton": next(choix)})


def test_partie_complete_avec_manche_3_rejouable(jeu, auto):
    gagner(jeu, auto, [0, 0, 1, 0])                 # suite, suite, refaire la manche 3, terminer
    manches = []
    while not jeu.partie_terminee and len(manches) < 10:
        manches.append(jeu.numero_manche)
        jeu.apres_rotation(jeu.cases[jeu.numero_manche].index("200"))
    assert manches == [1, 2, 3, 3]
    assert sauvegarde.lire(jeu.fichier_sauvegarde) is None


def test_le_joueur_change_a_chaque_nouvelle_manche(jeu, auto, pont):
    gagner(jeu, auto, [0])
    premier = jeu.gestion_joueurs.actuel
    jeu.proposer_reponse_bouton()
    assert jeu.numero_manche == 2 and jeu.numero_tour == 1
    assert jeu.gestion_joueurs.actuel is not premier
    assert pont.valeur("manche") == 2 and not jeu.interface.occupe


@pytest.mark.parametrize("reponse", [{"bouton": 0, "texte": "n'importe quoi"}, {"bouton": 1, "texte": ""}, None])
def test_proposition_fausse_ou_annulee_coute_des_points(jeu, auto, reponse):
    joueur = jeu.gestion_joueurs.actuel
    joueur.score = 500
    auto.sur("La devinette", reponse)
    assert jeu.proposer_reponse() is False
    assert joueur.score == 500 - regles.PENALITE_ENIGME


def test_bonus_enigme_plus_eleve_en_manche_1(jeu, auto):
    gagner(jeu, auto, [0])
    joueur = jeu.gestion_joueurs.actuel
    jeu.proposer_reponse()
    assert joueur.score == regles.BONUS_REPONSE[1] + regles.POINTS_PAR_MANCHE


def test_sauvegarde_et_reprise(jeu, auto, tmp_path):
    jeu.gestion_joueurs.joueurs[0].score = 777
    jeu.interface.reveler_lettre("e")
    jeu.numero_tour = 5
    jeu.sauvegarder()
    auto.vues.clear()
    reprise = Jeu(etat=sauvegarde.lire(jeu.fichier_sauvegarde), historique=Historique(None),
                  fichier_sauvegarde=None)
    assert not auto.vues                            # pas de nouveau tirage
    assert reprise.gestion_joueurs.joueurs[0].score == 777 and reprise.numero_tour == 5
    assert reprise.enigme.phrase == jeu.enigme.phrase and reprise.enigme.proposees == ["E"]


def test_demarrage_direct_a_une_manche(auto):
    partie = Jeu(["A", "B"], historique=Historique(None), fichier_sauvegarde=None, manche=3, score_depart=500)
    assert partie.numero_manche == 3 and "souviens toi" in partie.interface.cases_texte
    assert all(j.score == 500 for j in partie.gestion_joueurs.joueurs)


# ---------- mini-jeux ----------

def finir(ecran):
    ecran.cliquer("commencer")
    while ecran.etat["phase"] == "cours":
        ecran.battre()


def test_memory(jeu):
    joueurs = jeu.gestion_joueurs.joueurs
    m = mini_jeux.Memory(joueurs, joueurs, 350)
    assert len(m.etat["cases"]) == 10
    m.cliquer("couleurs")
    assert not m.avec_couleurs and m.la_question.type == "forme"
    assert m.etat["consigne"] != m.la_question.enonce           # question cachée pendant l'observation
    finir(m)
    assert m.etat["phase"] == "question" and m.etat["reponse"] == ""
    m.cliquer("voir_reponse")
    assert m.etat["surligne"] == m.la_question.position and m.etat["reponse"] == m.la_question.reponse
    m.cliquer("valider")
    assert m.gagnants is None                                    # personne de coché : bouton inactif
    m.cliquer("joueur:1")
    m.cliquer("valider")
    assert m.gagnants == [joueurs[1]]


def test_souviens_toi_et_personne(jeu):
    joueurs = jeu.gestion_joueurs.joueurs
    s = mini_jeux.SouvienToi(joueurs, joueurs, 350)
    finir(s)
    s.cliquer("voir_reponse")
    s.cliquer("joueur:0")
    s.cliquer("joueur:0")                                        # coché puis décoché
    s.cliquer("personne")
    assert s.gagnants == []


def test_image_floue(jeu, monkeypatch):
    from roue_noel import images_mystere
    monkeypatch.setattr(mini_jeux.ImageFloue, "PAS", 6000)       # moins d'images à flouter
    joueurs = jeu.gestion_joueurs.joueurs
    fichier = images_mystere.lister_images()[0]
    f = mini_jeux.ImageFloue(joueurs, joueurs, 350, fichier)
    premiere = f.etat["image"]
    finir(f)
    assert f.etat["image"] != premiere and f.etat["reponse"] == ""
    f.cliquer("voir_reponse")
    assert f.etat["reponse"] == images_mystere.nom_reponse(fichier)


def test_quizz_erreur_puis_succes(jeu):
    joueurs = jeu.gestion_joueurs.joueurs
    q = mini_jeux.QuizzEcran(joueurs, joueurs, 350, jeu.actions.quizz_musique)
    q.resultat = ["pas de réseau"]
    q.surveiller()
    assert q.etat["phase"] == "erreur" and "pas de réseau" in q.etat["consigne"]
    q.resultat = [None]
    q.surveiller()
    assert q.etat["phase"] == "cours"
    q.cliquer("voir_reponse")
    assert q.etat["phase"] == "reponse"


def test_abandon_annule_ou_confirme(jeu, auto, pont):
    joueurs = jeu.gestion_joueurs.joueurs
    m = mini_jeux.Memory(joueurs, joueurs, 350)
    m.cliquer("commencer")
    auto.sur("Abandonner", {"bouton": 1})
    m.cliquer("abandonner")
    assert m.decompte.isActive()                                 # « Non » : le chronomètre repart
    auto.regles[:] = [("Abandonner", {"bouton": 0})]
    m.cliquer("abandonner")
    assert not m.decompte.isActive() and m.gagnants is None
