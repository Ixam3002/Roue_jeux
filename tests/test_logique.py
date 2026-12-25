"""Tests de la logique pure (sans fenêtre)."""

import json

import pytest

from roue_noel import enigmes, estimation, images_mystere, memory_logique, sauvegarde, souviens_toi
from roue_noel.case_alea import equilibrage_case
from roue_noel.joueur import GestionJoueurs
from roue_noel.questions import BanqueQuestions
from roue_noel.regles import (
    BONUS_REPONSE,
    CASES_MANCHES,
    JEUX_HASARD,
    MINI_JEUX,
    NIVEAUX,
    Enigme,
    manche_suivante,
    meme_phrase,
    points_par_lettre,
)
from roue_noel.tirage import Historique


@pytest.fixture
def histo(tmp_path):
    return Historique(tmp_path / "historique.json")


# ---------- tirage sans répétition ----------

def test_historique_ne_repete_pas_puis_recommence(histo):
    tires = [histo.tirer("b", ["a", "b", "c"]) for _ in range(3)]
    assert sorted(tires) == ["a", "b", "c"]
    assert histo.tirer("b", ["a", "b", "c"]) in {"a", "b", "c"}      # tout est passé : on recommence


def test_historique_est_memorise_dans_le_fichier(tmp_path):
    fichier = tmp_path / "h.json"
    premier = Historique(fichier).tirer("b", ["a", "b"])
    suivant = Historique(fichier).tirer("b", ["a", "b"])
    assert {premier, suivant} == {"a", "b"}


def test_historique_fichier_corrompu(tmp_path):
    fichier = tmp_path / "h.json"
    fichier.write_text("{pas du json", encoding="utf-8")
    assert Historique(fichier).tirer("b", ["x"]) == "x"


# ---------- énigmes ----------

def test_banque_enigmes_valide():
    banque = enigmes.charger()
    assert len(banque) >= 150
    assert all(e["theme"] and e["phrase"].strip() for e in banque)
    assert len({e["phrase"] for e in banque}) == len(banque)         # pas de doublon


def test_enigme_tiree_sur_la_phrase_et_sans_repetition(histo):
    banque = [{"theme": "A", "phrase": "x" * 25 + str(i)} for i in range(5)] + \
             [{"theme": "B", "phrase": "y" * 25}]
    phrases = {enigmes.enigme_alea(banque, histo)[1] for _ in range(6)}
    assert len(phrases) == 6                    # les 6 phrases, même si un thème en a 5 et l'autre 1


def test_enigme_longueur_minimale(histo):
    banque = [{"theme": "A", "phrase": "court"}, {"theme": "A", "phrase": "une phrase vraiment assez longue"}]
    for _ in range(4):
        assert enigmes.enigme_alea(banque, histo)[1] == "une phrase vraiment assez longue"


# ---------- questions ----------

def test_questions_json_coherent():
    banque = BanqueQuestions(Historique(None))
    niveaux = {q["niveau"] for q in banque.questions}
    assert niveaux == set(NIVEAUX)
    for niveau in NIVEAUX:
        assert sum(q["niveau"] == niveau for q in banque.questions) >= 100
    assert all(q["question"].strip() and q["reponse"].strip() for q in banque.questions)


def test_tirage_question_du_bon_niveau_sans_repetition(histo):
    banque = BanqueQuestions(histo)
    vues = {banque.tirage_question("difficile")[1] for _ in range(20)}
    assert len(vues) == 20


def test_points_des_questions():
    assert [pts for _, pts in NIVEAUX.values()] == [100, 200, 300]


# ---------- règles / points ----------

def test_points_premiere_manche_plus_eleves():
    assert BONUS_REPONSE[1] > BONUS_REPONSE[2]
    valeurs = [int(c) for c in CASES_MANCHES[1] if c.isdigit()]
    autres = [int(c) for c in CASES_MANCHES[2] if c.isdigit()]
    assert sum(valeurs) / len(valeurs) > sum(autres) / len(autres)


def test_points_par_lettre():
    assert points_par_lettre("300", False) == 300
    assert points_par_lettre("question", True) == 200
    assert points_par_lettre("question", False) == 0
    assert points_par_lettre("passe", True) == 0


def test_nouvelles_cases_et_ancien_jeux_disparus():
    toutes = {c for cases in CASES_MANCHES.values() for c in cases}
    assert {"estimation", "souviens toi"} <= toutes
    assert not toutes & {"roue loto", "calcul mental"}
    assert set(MINI_JEUX) >= {"souviens toi"} and set(JEUX_HASARD) >= {"estimation"}
    assert manche_suivante(2) == 3 and manche_suivante(3) is None


def test_meme_phrase_ignore_accents_et_ponctuation():
    assert meme_phrase("Poser un LAPIN, a quelqu'un", "Poser un lapin à quelqu'un")


def test_enigme_restauree_avec_ses_lettres():
    e = Enigme("Thème", "Le Père Noël", proposees=["E", "L"])
    assert e.visible("e") and e.visible("L") and not e.visible("P")


def test_equilibrage_remplace_une_case_du_jeu_trop_tire():
    cases = ["a", "a", "b", "b"]
    nouvelles = equilibrage_case(cases, {"a": 5, "b": 0}, nb_tour=5)
    assert nouvelles.count("a") == 1 and nouvelles.count("b") == 3 and len(nouvelles) == 4


# ---------- estimation ----------

def test_banque_estimations():
    banque = estimation.charger()
    assert len(banque) >= 100
    assert {e["categorie"] for e in banque} == {"distance", "poids"}
    assert all(e["valeur"] > 0 and e["unite"] for e in banque)


@pytest.mark.parametrize("texte, attendu", [("1 200", 1200), ("1,5", 1.5), ("12 km", 12), ("  80kg", 80),
                                            ("abc", None), ("", None), (None, None)])
def test_lire_nombre(texte, attendu):
    assert estimation.lire_nombre(texte) == attendu


def test_classement_estimation_avec_egalite():
    classement = estimation.classer(100, {"A": 90, "B": 110, "C": 300, "D": 101})
    assert [(p, j) for p, j, _ in classement] == [(0, "D"), (1, "A"), (1, "B"), (3, "C")]


def test_formater():
    assert estimation.formater(1200, "km") == "1 200 km"
    assert estimation.formater(0.43, "kg") == "0.43 kg"


# ---------- memory ----------

def test_memory_serie_de_10_formes_sans_couleur():
    serie = memory_logique.generer_serie(False)
    assert len(serie) == 10
    assert all(e.couleur is None and memory_logique.code_couleur(e) == "#000000" for e in serie)
    assert all(a.forme != b.forme for a, b in zip(serie, serie[1:]))


def test_memory_questions_sans_couleur_ne_parlent_que_de_forme():
    for _ in range(30):
        serie = memory_logique.generer_serie(False)
        q = memory_logique.poser_question(serie, False)
        assert q.type == "forme" and q.reponse == serie[q.position - 1].forme


def test_memory_trois_types_de_questions_avec_couleurs():
    types = set()
    for _ in range(200):
        serie = memory_logique.generer_serie(True)
        q = memory_logique.poser_question(serie, True)
        cible = serie[q.position - 1]
        types.add(q.type)
        assert str(q.position) in q.enonce
        if q.type == "couleur":
            assert q.reponse == cible.couleur
        elif q.type == "forme":
            assert q.reponse == cible.forme
        else:
            assert cible.forme in q.reponse and cible.couleur.lower() in q.reponse
    assert types == {"forme", "couleur", "les deux"}


# ---------- souviens-toi ----------

def test_scene_souviens_toi():
    for _ in range(100):
        scene = souviens_toi.generer_scene()
        assert len({p.espece for p in scene}) == 3 and len({p.posture for p in scene}) == 3
        q = souviens_toi.poser_question(scene)
        assert q.enonce.endswith("?") and q.reponse


def test_question_porteur_toujours_sans_ambiguite():
    for _ in range(300):
        scene = souviens_toi.generer_scene()
        q = souviens_toi.poser_question(scene)
        if q.enonce.startswith("Quel personnage portait"):
            noms = [souviens_toi.PERSONNAGES[p.espece] for p in scene]
            assert q.reponse in noms


def test_grammaire_questions():
    assert souviens_toi.de("le lutin") == "du lutin"
    assert souviens_toi.accorder("vert", "écharpe") == "verte"
    assert souviens_toi.accorder("vert", "bonnet") == "vert"


# ---------- images ----------

def test_images_internet_et_sous_dossiers(tmp_path, histo):
    (tmp_path / "internet").mkdir()
    for nom in ("a.jpg", "internet/b.png", "internet/c.txt"):
        (tmp_path / nom).write_bytes(b"x")
    images = images_mystere.lister_images(tmp_path)
    assert [f.name for f in images] == ["a.jpg", "b.png"]
    choix = {images_mystere.choisir_image(images, histo, tmp_path).name for _ in range(2)}
    assert choix == {"a.jpg", "b.png"}


def test_images_du_depot_non_vides():
    assert len(images_mystere.lister_images()) >= 120


# ---------- sauvegarde ----------

def test_sauvegarde_aller_retour(tmp_path):
    fichier = tmp_path / "s.json"
    assert sauvegarde.lire(fichier) is None
    etat = {"joueurs": [{"nom": "Ana", "score": 120}], "index_actuel": 0, "manche": 2, "tour": 4}
    sauvegarde.ecrire(etat, fichier)
    lu = sauvegarde.lire(fichier)
    assert lu["manche"] == 2 and "Ana" in sauvegarde.resume(lu)
    sauvegarde.supprimer(fichier)
    assert sauvegarde.lire(fichier) is None


def test_sauvegarde_illisible_ou_ancienne_version(tmp_path):
    fichier = tmp_path / "s.json"
    fichier.write_text("pas du json", encoding="utf-8")
    assert sauvegarde.lire(fichier) is None
    fichier.write_text(json.dumps({"version": 0, "joueurs": [1]}), encoding="utf-8")
    assert sauvegarde.lire(fichier) is None


def test_joueurs_restaures():
    g = GestionJoueurs(["A", "B", "C"])
    g.joueurs[1].score = 350
    g.joueur_suivant()
    g2 = GestionJoueurs.depuis_etat(g.etat())
    assert [j.nom for j in g2.joueurs] == ["A", "B", "C"]
    assert g2.joueurs[1].score == 350 and g2.actuel.nom == "B"
