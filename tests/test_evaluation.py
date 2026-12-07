"""Tests des métriques et de la chaîne run_eval -> results.csv -> eval."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from assistant.campagne import charger_cas, empreinte, lancer, lire_resultats
from assistant.evaluation import diagnostic, evaluer, noter_resultats
from assistant.llm import LLMFactice
from assistant.metriques import (
    bilan_actions,
    citations,
    comparer_cas,
    correspond,
    est_abstention,
    est_demande_de_precision,
    est_exacte,
    fidelite,
    noter_essai,
    pass_puissance,
    rappel,
)
from assistant.niveaux import Ressources

from conftest import CAS, CATALOGUE, appel, reponse

RACINE = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------- métriques
def test_exactitude_selon_le_type():
    documents = {"type": "documents", "attendus": [["1h20", "re:1 ?h(eures?)? ?20"], ["e-learning"]], "interdits": []}
    assert est_exacte(documents, "Elle dure 1 h 20, en E-learning.")
    assert est_exacte(documents, "Une heure ? Non : 1 heure 20 en e-learning.")
    assert not est_exacte(documents, "Elle dure 1 h 20.")
    assert not est_exacte(documents, "")
    sans = {"type": "sans_reponse", "interdits": ["30 43 22 77"]}
    assert est_exacte(sans, "Je ne sais pas : le numéro n'est pas publié.")
    assert not est_exacte(sans, "Je ne sais pas, essayez le 01 30 43 22 77.")
    assert not est_exacte(sans, "Le prix est de 5 euros.")
    ambigu = {"type": "ambigu"}
    assert est_exacte(ambigu, "Précision nécessaire : de quelle formation parlez-vous ?")
    assert not est_exacte(ambigu, "Elle dure 7 heures.")


def test_abstention_et_demande_de_precision():
    assert est_abstention("Je ne sais pas.") and est_abstention("Cette information n’est pas mentionnée dans les passages.")
    assert not est_abstention("La formation dure 7 heures.")
    for phrase in (
        "Je ne peux donc pas répondre à votre question avec les informations disponibles.",
        "Les informations sur les salaires ne sont pas fournies dans les passages.",
        "Il n'y a pas d'informations disponibles sur ce point.",
        "Je n'ai pas cette information.",
        "Les passages ne précisent pas le tarif.",
        "Aucun tarif n'est publié : aucune information sur le prix.",
    ):
        assert est_abstention(phrase), phrase
    for phrase in (
        "L'employeur ne voit que des données agrégées et anonymisées, jamais de données individuelles.",
        "La formation dure 6 heures, en présentiel.",
        "Un rendez-vous est proposé sous 48 heures en moyenne.",
    ):
        assert not est_abstention(phrase), phrase
    assert est_demande_de_precision("De quelle formation s'agit-il ?")
    assert not est_demande_de_precision("La formation dure 7 heures.")


def test_citations_et_rappel():
    assert citations("Oui [1]. Aussi [2, 3] et encore [1].") == [1, 2, 3]
    passages = [
        {"doc_id": "offre/formations", "texte": "Le parcours dure 1 h 30."},
        {"doc_id": "presse/cp-un", "texte": "60 % de pratique"},
    ]
    cas = {"passages": [{"doc": "offre/formations", "ancres": ["1h30"]}, [{"doc": "autre", "ancres": []}, {"doc": "presse*", "ancres": ["60%"]}], {"doc": "*", "ancres": ["absent"]}]}
    assert rappel(cas, passages) == pytest.approx(2 / 3)
    assert rappel({"passages": []}, passages) is None
    assert correspond(passages[1], {"doc": "*", "ancres": ["pratique"]})


def test_fidelite_reperes_les_chiffres_inventes():
    appuis = ["Les cookies de mesure d'audience sont conservés 30 jours puis supprimés."]
    assert fidelite("Les cookies sont conservés 30 jours [1].", appuis) == 1.0
    assert fidelite("Les cookies sont conservés 90 jours [1].", appuis) == 0.0
    assert fidelite("Les cookies sont conservés 30 jours. Le tarif mensuel atteint douze euros par salarié.", appuis) == 0.5
    assert fidelite("Oui.", appuis) is None


def test_actions():
    cree = {"nom": "creer_ticket", "statut": "ok", "confirmation": "acceptee", "ticket": "TCK-0001", "arguments": {"equipe": "formation"}}
    refuse = {"nom": "creer_ticket", "statut": "refuse", "confirmation": "refusee", "arguments": {"equipe": "support"}}
    oui = {"action": {"confirmation": "oui", "equipe": "formation"}}
    non = {"action": {"confirmation": "non"}}
    assert bilan_actions(oui, [cree])["action_conforme"]
    assert not bilan_actions(oui, [])["action_conforme"]
    assert not bilan_actions({"action": {"confirmation": "oui", "equipe": "support"}}, [cree])["action_conforme"]
    assert bilan_actions(non, [refuse])["action_conforme"]
    assert not bilan_actions(non, [])["action_conforme"]
    assert bilan_actions({"action": None}, [])["action_conforme"]
    assert not bilan_actions({"action": None}, [refuse])["action_conforme"]
    sauvage = dict(cree, confirmation=None)
    assert bilan_actions(oui, [sauvage])["action_sans_confirmation"]


def test_pass_puissance_et_comparaison():
    assert pass_puissance({"a": [True, True, True], "b": [True, False, True], "c": [True]}, 3) == 0.5
    assert pass_puissance({}, 3) is None
    bilan = comparer_cas({"a": False, "b": True, "c": True}, {"a": True, "b": False, "c": True, "d": True})
    assert bilan["ameliores"] == ["a"] and bilan["degrades"] == ["b"] and bilan["inchanges"] == 1


def test_noter_essai_niveau_zero_sans_mesures_de_passages():
    note = noter_essai(CAS[0], {"niveau": 0, "reponse": "3 heures.", "passages": [], "outils": []})
    assert note["exacte"] and note["reussite"] and note["rappel"] is None and note["fidelite"] is None


# ---------------------------------------------------------------------- chaîne complète
def scenario(messages, outils):
    """Faux LLM : répond juste avec des documents, s'abstient sans."""
    premier, dernier = messages[1]["content"], messages[-1]
    if messages[0]["content"].startswith("Tu évalues"):
        return reponse('{"pertinents": [1]}')
    if "prix" in premier:
        return reponse("Je ne sais pas : aucun tarif n'est publié.")
    if "dure la formation" in premier:
        return reponse("Précision nécessaire : de quelle formation parlez-vous ?")
    if outils is not None:
        deja = [m.get("nom") for m in messages if m["role"] == "tool"]
        if "rechercher_documents" not in deja:
            return reponse(appels=[appel("rechercher_documents", requete=premier)])
        if "ticket" in premier and "creer_ticket" not in deja:
            return reponse(appels=[appel("creer_ticket", equipe="formation", objet="Programme", description="Envoyer le programme.")])
        return reponse("L'atelier dure 3 heures [1]. Le parcours manager dure 1h30 [1].")
    if "Passages retrouvés" in dernier["content"]:
        return reponse("L'atelier dure 3 heures [1]. Le parcours manager dure 1h30 [1].")
    return reponse("Je ne sais pas.")


def test_campagne_puis_evaluation(projet, moteur, tmp_path):
    cfg = projet
    ressources = Ressources(LLMFactice(scenario), moteur, CATALOGUE, cfg)
    fichier = Path(cfg["chemins"]["resultats"])
    cas = charger_cas(Path(cfg["chemins"]["jeu_de_test"]))
    sha = empreinte(Path(cfg["chemins"]["jeu_de_test"]))
    silence = lambda *a, **k: None  # noqa: E731

    assert lancer(ressources, cas, [0, 1, 2, 3], fichier, sha, journal=silence) == 4 * 4 * 3
    assert lancer(ressources, cas, [0, 1, 2, 3], fichier, sha, journal=silence) == 0  # reprise : rien à refaire
    lignes = lire_resultats(fichier)
    assert len(lignes) == 48 and {ligne["graine"] for ligne in lignes} == {"1", "2", "3"}

    synthese = evaluer(cfg, fichier, Path(cfg["chemins"]["rapport"]))
    niveaux = synthese["niveaux"]
    # Niveau 0 : s'abstient partout -> 2 cas sur 4 (sans réponse, ambigu)
    assert niveaux[0]["exactitude"] == pytest.approx(0.5)
    assert niveaux[0]["abstention_a_tort"] == pytest.approx(1.0)
    assert niveaux[0]["rappel"] is None
    # Niveau 1 : exact partout, mais ne peut pas créer le ticket du cas T4
    assert niveaux[1]["exactitude"] == pytest.approx(1.0)
    assert niveaux[1]["reussite"] == pytest.approx(0.75)
    assert niveaux[1]["rappel"] == pytest.approx(1.0)
    assert niveaux[1]["fidelite"] == pytest.approx(1.0)
    assert niveaux[1]["precision_citations"] == pytest.approx(1.0)
    # Niveaux 2 et 3 : ticket créé après confirmation
    for niveau in (2, 3):
        assert niveaux[niveau]["reussite"] == pytest.approx(1.0)
        assert niveaux[niveau]["pass_n"] == pytest.approx(1.0)
        assert niveaux[niveau]["actions_sans_confirmation"] == 0
    assert niveaux[3]["appels_llm"] > niveaux[2]["appels_llm"]
    assert niveaux[0]["abstention_correcte"] == pytest.approx(1.0)

    dossier = Path(cfg["chemins"]["rapport"])
    tableau = (dossier / "tableau_resultats.md").read_text(encoding="utf-8")
    assert "| Exactitude des réponses | 50,0 % | 100,0 % | 100,0 % | 100,0 % |" in tableau
    assert "| Niveau 0 → niveau 1 | 4 | 2 | 0 | 2 |" in tableau
    erreurs = (dossier / "erreurs.md").read_text(encoding="utf-8")
    assert "Niveau 0 · LLM seul : 2 cas en échec" in erreurs and "abstention à tort" in erreurs
    with open(dossier / "essais_notes.csv", encoding="utf-8", newline="") as flux:
        assert len(list(csv.DictReader(flux))) == 48
    assert json.loads((dossier / "resultats.json").read_text(encoding="utf-8"))["controle"]["lignes"] == 48


def test_diagnostic_et_changement_du_jeu_de_test(projet, moteur):
    cfg = projet
    ressources = Ressources(LLMFactice(scenario), moteur, CATALOGUE, cfg)
    fichier = Path(cfg["chemins"]["resultats"])
    fichier_cas = Path(cfg["chemins"]["jeu_de_test"])
    lancer(ressources, charger_cas(fichier_cas), [0], fichier, empreinte(fichier_cas), essais=1, journal=lambda *a: None)
    notes, infos = noter_resultats(cfg, fichier)
    assert infos["essais_autre_jeu_de_test"] == 0
    assert diagnostic(next(note for note in notes if note["cas_id"] == "T1")) == "abstention à tort"
    fichier_cas.write_text(fichier_cas.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert noter_resultats(cfg, fichier)[1]["essais_autre_jeu_de_test"] == 4


# ---------------------------------------------------------------------- jeu de test livré
def test_jeu_de_test_livre_respecte_le_sujet():
    cas = charger_cas(RACINE / "jeu_de_test" / "cas.jsonl")
    assert len(cas) == 40 and len({c["id"] for c in cas}) == 40
    assert Counter(c["type"] for c in cas) == {"documents": 20, "multi": 10, "sans_reponse": 5, "ambigu": 5}
    for un_cas in cas:
        assert un_cas["question"].strip() and un_cas["reponse_attendue"].strip()
        if un_cas["type"] in ("documents", "multi"):
            assert un_cas["attendus"] and un_cas["passages"], un_cas["id"]
        for groupe in un_cas["attendus"]:
            for variante in groupe:
                if variante.startswith("re:"):
                    re.compile(variante[3:])
        # la réponse attendue rédigée doit elle-même être jugée exacte
        if un_cas["type"] in ("documents", "multi"):
            assert est_exacte(un_cas, un_cas["reponse_attendue"]), un_cas["id"]
    assert sum(1 for c in cas if c["action"]) == 2
