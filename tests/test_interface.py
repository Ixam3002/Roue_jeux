"""Tests de l'ensemble du logiciel, sans fenêtre visible (Qt « offscreen »).

Les fenêtres modales sont remplacées par un « joueur automatique » : chaque fenêtre est dessinée
(grab) pour vérifier qu'elle s'affiche, puis une réponse est choisie.
"""

import pytest
from PySide6.QtWidgets import QApplication, QDialog

from roue_noel import dialogues, mini_jeux, regles, sauvegarde
from roue_noel.dialogues import Accueil, _Boite, _BoiteMise, _ClavierLettres
from roue_noel.interface import ETAPES_JAUGE, couleur_jauge
from roue_noel.jeu import Jeu
from roue_noel.lecture_sons import sons
from roue_noel.tirage import Historique


@pytest.fixture(scope="session")
def app():
    application = QApplication.instance() or QApplication([])
    sons.actif = False
    return application


@pytest.fixture(autouse=True)
def pas_de_spotify(monkeypatch):
    """Aucun accès réseau ni navigateur pendant les tests."""
    def refuse(self):
        raise RuntimeError("Spotify désactivé dans les tests")
    monkeypatch.setattr("roue_noel.quizz_musique.QuizzMusique.choisir_piste_aleatoire", refuse)


class Automate:
    """Répond aux fenêtres à la place du joueur et garde la trace de ce qui a été affiché."""

    def __init__(self):
        self.vues = []              # titres des fenêtres affichées
        self.regles = []            # [(fragment de titre, fonction(fenetre))]
        self.mise = 50

    def sur(self, fragment, fonction):
        self.regles.append((fragment, fonction))

    def __call__(self, fenetre):
        fenetre.show()
        fenetre.grab()              # force le dessin complet de la fenêtre
        titre = fenetre.windowTitle()
        self.vues.append(titre)
        for fragment, fonction in self.regles:
            if fragment in titre:
                if fonction(fenetre) is not False:
                    return QDialog.Accepted
        self.par_defaut(fenetre)
        return QDialog.Accepted

    def par_defaut(self, fenetre):
        if isinstance(fenetre, _ClavierLettres):
            fenetre._choisir("S")
        elif isinstance(fenetre, _BoiteMise):
            fenetre.mise = min(self.mise, fenetre.score_max)
            fenetre._valider()
        elif isinstance(fenetre, _Boite):
            if fenetre.champ is not None:
                fenetre.champ.setText("123")
            valeur = next(iter(fenetre.boutons))
            if hasattr(fenetre, "verdict"):         # question : voir la réponse puis valider
                fenetre.choisir("voir")
                valeur = True
            fenetre.choisir(valeur)
        elif isinstance(fenetre, mini_jeux.SelectionParticipants):
            fenetre.accept()
        else:
            fenetre.accept()


@pytest.fixture
def auto(app, monkeypatch):
    automate = Automate()
    monkeypatch.setattr(QDialog, "exec", lambda self: automate(self))
    return automate


@pytest.fixture
def jeu(app, auto, tmp_path):
    partie = Jeu(["Ana", "Ben", "Chloé"], historique=Historique(tmp_path / "h.json"),
                 fichier_sauvegarde=tmp_path / "s.json")
    partie.interface.resize(1280, 720)
    yield partie
    partie.interface.anim.stop()
    partie.interface.close()


# ---------- fenêtre principale ----------

def test_fenetre_principale_se_dessine_a_plusieurs_tailles(jeu):
    for taille in [(1920, 1080), (1280, 720), (820, 500)]:
        jeu.interface.resize(*taille)
        jeu.interface.show()
        assert not jeu.interface.grab().isNull()


def test_jauge_progression_des_couleurs():
    couleurs = [couleur_jauge(x / 10).name() for x in range(11)]
    assert len(set(couleurs)) == 11                         # chaque palier a sa couleur
    assert couleurs[0] == ETAPES_JAUGE[0][1].lower() and couleurs[-1] == ETAPES_JAUGE[-1][1].lower()
    assert couleur_jauge(-1).name() == couleurs[0] and couleur_jauge(5).name() == couleurs[-1]


def test_accueil_et_fenetres_se_dessinent(app, auto):
    accueil = Accueil()
    accueil.champ.setText("Zoé")
    accueil.ajouter()
    assert accueil.noms == ["Zoé"]
    accueil.show()
    assert not accueil.grab().isNull()
    accueil.timer.stop()


def test_dialogue_petit_ecran_reste_dans_l_ecran(app, monkeypatch):
    monkeypatch.setattr(dialogues, "zone_ecran",
                        lambda _=None: type("Z", (), {"width": lambda s: 800, "height": lambda s: 600,
                                                      "left": lambda s: 0, "top": lambda s: 0})())
    fenetre = _Boite(None, "Petit écran", "Un texte " * 40, "lapin", [("OK", True)])
    fenetre.show()
    assert fenetre.width() <= 760 and fenetre.height() <= 560
    fenetre.timer.stop()


# ---------- dialogues ----------

def test_proposition_sans_reponse_apres_10_secondes(app):
    boite = _Boite(None, "Proposition", "Veux-tu ?", "lutin", [("Oui !", True), ("Non", False)],
                   delai=10, defaut=False)
    assert boite.boutons[False].text() == "Non (10)"
    for _ in range(9):
        boite._decompter()
    assert boite.valeur is None and boite.boutons[False].text() == "Non (1)"
    boite._decompter()
    assert boite.valeur is False                             # la réponse est « non » automatiquement
    boite.timer.stop()


def test_question_et_reponse_dans_la_meme_fenetre(app):
    boite = dialogues._BoiteQuestion(None, "Q", "Quelle capitale ?", "Paris")
    assert "Paris" not in boite.texte.text()
    boite.choisir("voir")
    assert "Paris" in boite.texte.text() and set(boite.boutons) == {True, False}
    boite.choisir(True)
    assert boite.valeur is True
    boite.timer.stop()


def test_mise_retour_en_arriere(app):
    boite = _BoiteMise(None, "Mise", "texte", 300, "cadeau", retour=True, depart=120)
    assert boite.mise == 120
    boite._retour()
    assert boite.revenir
    boite.timer.stop()


# ---------- cases de la roue ----------

def test_mises_avec_retour_en_arriere(jeu, auto):
    appels = []

    def mise(fenetre):
        if not isinstance(fenetre, _BoiteMise):
            return False                        # confirmation finale : réponse par défaut
        appels.append(fenetre.mise)
        i = len(appels)
        if i in (1, 4, 5):
            fenetre.mise = 50
        if i == 2:
            fenetre.mise = 100
            fenetre._retour()                    # Ben revient sur la mise d'Ana
        elif i == 3:
            assert fenetre.mise == 50            # la mise d'Ana est conservée
            fenetre._valider()
        else:
            fenetre._valider()
        return True

    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = 500
    auto.sur("Blackjack", mise)
    mises = jeu.actions._recueillir_mises("blackjack", jeu.gestion_joueurs.joueurs)
    assert mises is not None and len(mises) == 3
    assert len(appels) == 5                      # Ana, Ben (retour), Ana, Ben, Chloé


def test_jeu_de_hasard_distribue_les_gains(jeu, auto):
    jeu.gestion_joueurs.joueurs[0].score = 1000
    total_avant = sum(j.score for j in jeu.gestion_joueurs.joueurs)
    jeu.actions.jeux_hasard("blackjack")
    assert "Le podium" in auto.vues
    assert sum(j.score for j in jeu.gestion_joueurs.joueurs) != total_avant   # gains versés


def test_estimation_classe_et_paie(jeu, auto):
    ana, ben, chloe = jeu.gestion_joueurs.joueurs
    for j in (ana, ben, chloe):
        j.score = 500
    sujet = {"question": "Combien ?", "valeur": 100, "unite": "km", "categorie": "distance"}
    jeu.actions.banque_estimations = [sujet]
    reponses = iter(["1000", "99", "130"])       # Ben est le plus proche, puis Chloé, puis Ana

    def saisie(fenetre):
        fenetre.champ.setText(next(reponses))
        fenetre.choisir(True)

    auto.sur("Estimation", lambda f: saisie(f) if isinstance(f, _Boite) and f.champ else False)
    jeu.actions.jeux_hasard("estimation")
    # mise 50 chacun : Ben 1er (× 4), Chloé 2e (× 2), Ana 3e (× 1,5)
    assert (ana.score, ben.score, chloe.score) == (525, 650, 550)


def test_question_bonne_reponse_donne_les_points(jeu, auto):
    joueur = jeu.gestion_joueurs.actuel
    niveau = {"i": 0}

    def choix(fenetre):
        niveau["i"] += 1
        fenetre.choisir("difficile")

    auto.sur("Question pour", choix)
    assert jeu.actions._poser_question(joueur) is True
    assert joueur.score == 300


def test_mini_jeux_tous_selectionnes_par_defaut(jeu, app):
    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = 200
    selection = mini_jeux.SelectionParticipants(jeu.interface, "memory", jeu.gestion_joueurs.joueurs)
    assert selection.participants == jeu.gestion_joueurs.joueurs
    assert selection.lancer.isEnabled()
    selection.timer.stop()


def test_mini_jeu_selection_exclut_les_joueurs_sans_points(jeu, app):
    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = 200
    jeu.gestion_joueurs.joueurs[1].score = 10
    selection = mini_jeux.SelectionParticipants(jeu.interface, "memory", jeu.gestion_joueurs.joueurs)
    assert jeu.gestion_joueurs.joueurs[1] not in selection.participants
    selection.timer.stop()


def _piloter_plein_ecran(fenetre, etapes):
    fenetre.show()
    fenetre.grab()
    for etape in etapes:
        etape()
        fenetre.grab()
    fenetre.decompte.stop()


def test_memory_complet(jeu, app):
    joueurs = jeu.gestion_joueurs.joueurs
    m = mini_jeux.Memory(jeu.interface, joueurs, joueurs, 350)
    assert len(m.cases) == 10 and m.avec_couleurs
    m._basculer_couleurs()
    assert not m.avec_couleurs and m.la_question.type == "forme"
    assert all(c.element.couleur is None for c in m.cases)
    m._basculer_couleurs()
    assert all(c.element.couleur for c in m.cases)

    def ecouler():
        while m.secondes > 0:
            m._decompter()

    _piloter_plein_ecran(m, [ecouler, m._question, m._reponse])
    assert m.cases[m.la_question.position - 1].surligne
    m._cocher(joueurs[0], m.boutons.itemAt(0).widget() if m.boutons.count() else mini_jeux.QWidget())
    m._terminer()
    assert m.gagnants == [joueurs[0]]


def test_souviens_toi_complet(jeu, app):
    joueurs = jeu.gestion_joueurs.joueurs
    s = mini_jeux.SouvienToi(jeu.interface, joueurs, joueurs, 350)

    def ecouler():
        while s.secondes > 0:
            s._decompter()

    _piloter_plein_ecran(s, [ecouler, s._poser, s._reponse])
    assert s.la_question.reponse in s.titre.text()
    s._personne()
    assert s.gagnants == []


def test_image_floue_complet(jeu, app):
    from roue_noel import images_mystere
    joueurs = jeu.gestion_joueurs.joueurs
    fichier = images_mystere.lister_images()[0]
    f = mini_jeux.ImageFloue(jeu.interface, joueurs, joueurs, 350, fichier)
    _piloter_plein_ecran(f, [f._decompter, f._decompter, f._devoiler])
    f.decompte.stop()


def test_chaque_case_de_la_roue_s_execute(jeu, auto):
    """Fait tomber la roue sur chaque case des trois manches : aucune ne plante."""
    for manche in (1, 2, 3):
        jeu.numero_manche = manche
        jeu.interface.reinitialiser_pour_manche(jeu.cases[manche], jeu.enigme)
        for index, case in enumerate(jeu.cases[manche]):
            if case in ("quizz musique",):               # demande Spotify : hors test
                continue
            for joueur in jeu.gestion_joueurs.joueurs:
                joueur.score = max(joueur.score, 500)
            jeu.apres_rotation(index)
            assert not jeu.interface.occupe
    assert "Mini-jeu terminé" in auto.vues or "Mini-jeu" in " ".join(auto.vues)


# ---------- déroulement de la partie ----------

def _joueur_automatique(jeu, auto, refaire_derniere=True):
    """Trouve l'énigme dès qu'on la propose ; choisit « refaire » une fois en manche 3."""
    etat = {"refait": False, "manches": [], "joueurs_debut": []}

    def saisie(fenetre):
        if "devinette" in fenetre.windowTitle().lower() and fenetre.champ is not None:
            fenetre.champ.setText(jeu.enigme.phrase)
            fenetre.choisir(True)
            return True
        return False

    def fin_manche(fenetre):
        etat["manches"].append(jeu.numero_manche)
        etat["joueurs_debut"].append(jeu.gestion_joueurs.actuel.nom)
        if jeu.numero_manche == 3 and refaire_derniere and not etat["refait"]:
            etat["refait"] = True
            fenetre.choisir("refaire")
        elif jeu.numero_manche == 3:
            fenetre.choisir("fin")
        else:
            fenetre.choisir("suite")

    auto.sur("La devinette", saisie)
    auto.sur("Fin de la manche", fin_manche)
    auto.sur("Proposition", lambda f: f.choisir(True))
    return etat


def test_partie_complete_avec_manche_3_rejouable(jeu, auto):
    etat = _joueur_automatique(jeu, auto)
    for _ in range(40):
        if jeu.partie_terminee:
            break
        jeu.apres_rotation(0)
    assert jeu.partie_terminee
    assert etat["manches"] == [1, 2, 3, 3]                   # la manche 3 a été refaite
    assert etat["refait"]
    assert sauvegarde.lire(jeu.fichier_sauvegarde) is None   # sauvegarde effacée à la fin


def test_le_joueur_change_a_chaque_nouvelle_manche(jeu, auto):
    etat = _joueur_automatique(jeu, auto)
    premier = jeu.gestion_joueurs.actuel
    jeu.apres_rotation(0)                    # case « question » : joue puis trouve la phrase
    suivant = jeu.gestion_joueurs.actuel
    assert jeu.numero_manche == 2
    assert suivant is not premier
    assert jeu.numero_tour == 1
    assert etat["manches"][0] == 1


def test_proposition_fausse_ou_annulee_fait_perdre_des_points(jeu, auto):
    joueur = jeu.gestion_joueurs.actuel
    joueur.score = 500
    auto.sur("La devinette", lambda f: (f.champ.setText("n'importe quoi"), f.choisir(True)) and True)
    assert jeu.proposer_reponse() is False
    assert joueur.score == 500 - regles.PENALITE_ENIGME
    auto.regles.clear()
    auto.sur("La devinette", lambda f: f.choisir(None))     # annulation
    assert jeu.proposer_reponse() is False
    assert joueur.score == 500 - 2 * regles.PENALITE_ENIGME


def test_bonus_enigme_plus_eleve_en_manche_1(jeu, auto):
    joueur = jeu.gestion_joueurs.actuel
    joueur.score = 0
    auto.sur("La devinette", lambda f: (f.champ.setText(jeu.enigme.phrase), f.choisir(True)) and True)
    auto.sur("Fin de la manche", lambda f: f.choisir("suite"))
    jeu.proposer_reponse()
    assert joueur.score == regles.BONUS_REPONSE[1] + regles.POINTS_PAR_MANCHE


def test_sauvegarde_et_reprise_de_partie(jeu, auto, tmp_path):
    jeu.gestion_joueurs.joueurs[0].score = 777
    jeu.interface.reveler_lettre("e")
    jeu.numero_tour = 5
    jeu.sauvegarder()
    etat = sauvegarde.lire(jeu.fichier_sauvegarde)
    assert etat is not None

    reprise = Jeu(etat=etat, historique=Historique(tmp_path / "h.json"),
                  fichier_sauvegarde=tmp_path / "s2.json")
    try:
        assert [j.nom for j in reprise.gestion_joueurs.joueurs] == [j.nom for j in jeu.gestion_joueurs.joueurs]
        assert reprise.gestion_joueurs.joueurs[0].score == 777
        assert reprise.numero_tour == 5 and reprise.numero_manche == 1
        assert reprise.enigme.phrase == jeu.enigme.phrase and reprise.enigme.proposees == ["E"]
        assert reprise.cases == jeu.cases
    finally:
        reprise.interface.anim.stop()
        reprise.interface.close()


def test_la_roue_affichee_suit_les_cases_reequilibrees(jeu, auto):
    jeu.numero_manche = 2
    jeu.interface.reinitialiser_pour_manche(jeu.cases[2], jeu.enigme)
    jeu.compteurs[2].update({"blackjack": 9, "5 dés": 0})
    jeu.numero_tour = 6
    jeu.tour_suivant()
    assert jeu.interface.cases_texte == jeu.cases[2]


def test_demarrage_direct_a_une_manche(app, auto):
    partie = Jeu(["A", "B"], historique=Historique(None), fichier_sauvegarde=None, manche=3, score_depart=500)
    try:
        assert partie.numero_manche == 3 and "souviens toi" in partie.interface.cases_texte
        assert all(j.score == 500 for j in partie.gestion_joueurs.joueurs)
        partie.sauvegarder()                      # sans fichier : ne fait rien
    finally:
        partie.interface.anim.stop()
        partie.interface.close()


@pytest.mark.parametrize("case", ["blackjack", "5 dés", "bataille", "estimation", "memory",
                                  "image floue", "souviens toi"])
def test_lancer_un_jeu_directement(jeu, auto, case):
    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = 500
    jeu.lancer_case(case)
    assert not jeu.interface.occupe and len(auto.vues) > 1


def test_retour_en_arriere_depuis_la_confirmation_finale(jeu, auto):
    """On peut corriger la mise du dernier joueur après l'avoir validée."""
    for joueur in jeu.gestion_joueurs.joueurs:
        joueur.score = 500
    mises_saisies = []
    confirmations = []

    def mise(fenetre):
        fenetre.mise = 50 if len(mises_saisies) < 3 else 150      # 4e saisie = correction
        mises_saisies.append(fenetre.mise)
        fenetre._valider()
        return True

    def confirmation(fenetre):
        confirmations.append(1)
        fenetre.choisir(dialogues.RETOUR if len(confirmations) == 1 else "ok")
        return True

    auto.sur("Blackjack", lambda f: mise(f) if isinstance(f, _BoiteMise) else confirmation(f))
    mises = jeu.actions._recueillir_mises("blackjack", jeu.gestion_joueurs.joueurs)
    dernier = jeu.gestion_joueurs.joueurs[-1]
    assert mises[dernier] == 150 and len(mises_saisies) == 4 and len(confirmations) == 2
