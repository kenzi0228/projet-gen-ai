"""Tests des outils, de la boucle d'agent et de la recherche corrective, avec un faux LLM."""
from __future__ import annotations

import json

import pytest

from assistant.agent import Usage, executer_agent, extraire_appels_du_texte
from assistant.crag import lire_pertinents, recherche_corrective
from assistant.llm import LLMFactice
from assistant.niveaux import Ressources, repondre
from assistant.outils import NOMS_OUTILS, BoiteAOutils, evaluer_expression

from conftest import CATALOGUE, appel, reponse


def boite(moteur, tmp_path, accepte=False):
    return BoiteAOutils(lambda requete: moteur.chercher(requete), CATALOGUE, tmp_path / "tickets.jsonl", lambda nom, arguments: accepte)


# ---------------------------------------------------------------------- outils
def test_calculatrice():
    assert evaluer_expression("12 * (80 + 420) / 60") == 100
    assert evaluer_expression("1 200 × 38 %") == pytest.approx(456)
    assert evaluer_expression("9,5 + 0,5") == 10
    assert evaluer_expression("round(290 * 70 %)") == 203


@pytest.mark.parametrize("expression", ["__import__('os').system('ls')", "open('x')", "a + 1", "2 ** 999", "(1).__class__"])
def test_calculatrice_refuse_le_code(expression):
    with pytest.raises((ValueError, SyntaxError)):
        evaluer_expression(expression)


def test_catalogue_filtre_et_numerote(moteur, tmp_path):
    outils = boite(moteur, tmp_path)
    tout = outils.executer("consulter_catalogue", {"categorie": "formations"})
    assert "2 fiche(s)" in tout and "[1]" in tout and "[2]" in tout
    filtre = outils.executer("consulter_catalogue", {"categorie": "formations", "filtre": "e-learning"})
    assert "Parcours manager" in filtre and "stress" not in filtre
    assert "[2]" in filtre  # même fiche, même numéro
    assert "Aucune fiche" in outils.executer("consulter_catalogue", {"categorie": "formations", "filtre": "yoga"})
    assert outils.journal[0]["statut"] == "ok"
    erreur = outils.executer("consulter_catalogue", {"categorie": "tarifs"})
    assert erreur.startswith("Erreur") and outils.journal[-1]["statut"] == "erreur"


def test_ticket_jamais_cree_sans_confirmation(moteur, tmp_path):
    arguments = {"equipe": "formation", "objet": "Programme", "description": "Envoyer le programme au client."}
    refus = boite(moteur, tmp_path, accepte=False)
    assert "annulée" in refus.executer("creer_ticket", arguments)
    assert refus.journal[-1]["confirmation"] == "refusee"
    assert not (tmp_path / "tickets.jsonl").exists()

    accord = boite(moteur, tmp_path, accepte=True)
    assert "TCK-0001" in accord.executer("creer_ticket", arguments)
    assert accord.journal[-1]["confirmation"] == "acceptee"
    ticket = json.loads((tmp_path / "tickets.jsonl").read_text(encoding="utf-8"))
    assert ticket["equipe"] == "formation"
    assert "Erreur" in accord.executer("creer_ticket", {"equipe": "direction", "objet": "x", "description": "y"})


def test_outil_inconnu(moteur, tmp_path):
    outils = boite(moteur, tmp_path)
    assert "Outil inconnu" in outils.executer("supprimer_client", {})


# ---------------------------------------------------------------------- boucle d'agent
def test_agent_recherche_puis_repond(moteur, tmp_path):
    client = LLMFactice([
        reponse(appels=[appel("rechercher_documents", requete="durée cookies")]),
        reponse("Les cookies sont conservés 30 jours [1]."),
    ])
    usage = Usage()
    outils = boite(moteur, tmp_path)
    texte, trace = executer_agent(client, "Durée des cookies ?", outils, usage)
    assert texte == "Les cookies sont conservés 30 jours [1]."
    assert trace[0]["outil"] == "rechercher_documents"
    assert outils.registre[0]["doc_id"] == "legal/cookies"
    assert usage.appels_llm == 2 and usage.tokens_entree == 20
    dernier = client.appels[-1]["messages"][-1]
    assert dernier["role"] == "tool" and "[1]" in dernier["content"]


def test_agent_lit_un_appel_ecrit_en_json_dans_le_texte(moteur, tmp_path):
    client = LLMFactice([
        reponse('Je calcule : {"name": "calculer", "arguments": {"expression": "6 + 7"}}'),
        reponse("Le total est de 13 heures."),
    ])
    texte, trace = executer_agent(client, "Total ?", boite(moteur, tmp_path), Usage())
    assert trace[0]["outil"] == "calculer" and "13" in trace[0]["resultat"]
    assert texte == "Le total est de 13 heures."
    assert extraire_appels_du_texte("Bonjour, pas d'outil ici {x}", NOMS_OUTILS) == []
    nomme = extraire_appels_du_texte('Je calcule : [calculer]{"expression":"10 + 15"} puis je réponds.', NOMS_OUTILS)
    assert nomme == [{"id": "texte_0", "nom": "calculer", "arguments": {"expression": "10 + 15"}}]
    assert extraire_appels_du_texte("J'utilise calculer pour additionner.", NOMS_OUTILS) == []


def test_agent_s_arrete_a_la_limite_d_etapes_et_ne_rejoue_pas_un_appel(moteur, tmp_path):
    def toujours_chercher(messages, outils):
        if outils is None:
            return reponse("Je ne sais pas.")
        return reponse(appels=[appel("rechercher_documents", requete="tarif")])

    client = LLMFactice(toujours_chercher)
    outils = boite(moteur, tmp_path)
    texte, trace = executer_agent(client, "Tarif ?", outils, Usage(), etapes_max=3)
    assert texte == "Je ne sais pas."
    assert len(outils.journal) == 1  # l'appel identique n'est exécuté qu'une fois
    assert "déjà effectué" in trace[1]["resultat"]
    assert trace[-1]["resultat"] == "limite d'étapes atteinte"


def test_agent_relance_une_fois_quand_aucun_outil_n_est_utilise(moteur, tmp_path):
    client = LLMFactice([
        reponse("Je ne sais pas."),
        reponse(appels=[appel("rechercher_documents", requete="cookies durée")]),
        reponse("Les cookies sont conservés 30 jours [1]."),
    ])
    usage = Usage()
    texte, trace = executer_agent(client, "Durée des cookies ?", boite(moteur, tmp_path), usage)
    assert texte == "Les cookies sont conservés 30 jours [1]." and usage.appels_llm == 3
    assert trace[0]["resultat"].startswith("relance") and trace[1]["outil"] == "rechercher_documents"

    # Une demande de précision n'est pas relancée, et la relance n'a lieu qu'une fois.
    precision = LLMFactice([reponse("Précision nécessaire : de quelle formation parlez-vous ?")])
    texte, trace = executer_agent(precision, "Durée ?", boite(moteur, tmp_path), Usage())
    assert texte.startswith("Précision") and trace == []
    tetu = LLMFactice([reponse("Je ne sais pas."), reponse("Je ne sais toujours pas.")])
    texte, trace = executer_agent(tetu, "Prix ?", boite(moteur, tmp_path), Usage())
    assert texte == "Je ne sais toujours pas." and len(trace) == 1


def test_agent_demande_confirmation_avant_le_ticket(moteur, tmp_path):
    scenario = [
        reponse(appels=[appel("creer_ticket", equipe="support", objet="Intervention", description="Demande d'intervention.")]),
        reponse("Le ticket n'a pas été créé, faute de confirmation."),
    ]
    outils = boite(moteur, tmp_path, accepte=False)
    texte, _ = executer_agent(LLMFactice(scenario), "Ouvre un ticket.", outils, Usage())
    assert "pas été créé" in texte
    assert outils.journal[0]["statut"] == "refuse"


# ---------------------------------------------------------------------- recherche corrective
def test_lire_pertinents():
    assert lire_pertinents('{"pertinents": [2, 1, 2, 9]}', 3) == [2, 1]
    assert lire_pertinents('Voici : {"pertinents": ["1"]} merci', 3) == [1]
    assert lire_pertinents("aucune idée", 3) is None


def test_recherche_corrective_reformule_quand_rien_n_est_pertinent(moteur, cfg):
    client = LLMFactice([
        reponse('{"pertinents": []}'),
        reponse("durée conservation cookies"),
        reponse('{"pertinents": [1]}'),
    ])
    usage, journal = Usage(), []
    gardes = recherche_corrective(client, moteur, "Durée des traceurs ?", "traceurs navigateur", cfg, usage, 1, journal)
    assert [p["doc_id"] for p in gardes] == ["legal/cookies"]
    assert len(journal) == 2 and journal[1]["requete"] == "durée conservation cookies"
    assert usage.appels_llm == 3


def test_recherche_corrective_renvoie_vide_si_rien_d_utile(moteur, cfg):
    client = LLMFactice([reponse('{"pertinents": []}'), reponse("tarif prix abonnement"), reponse('{"pertinents": []}')])
    assert recherche_corrective(client, moteur, "Prix ?", "prix", cfg, Usage(), 1, []) == []


def test_recherche_corrective_garde_tout_si_la_notation_est_illisible(moteur, cfg):
    client = LLMFactice([reponse("je ne suis pas sûr")])
    journal = []
    gardes = recherche_corrective(client, moteur, "Cookies ?", "cookies", cfg, Usage(), 1, journal)
    assert len(gardes) == 2 and journal[0]["notation_lisible"] is False


# ---------------------------------------------------------------------- niveaux
def test_les_quatre_niveaux_avec_un_faux_llm(moteur, cfg, tmp_path):
    def scenario(messages, outils):
        dernier = messages[-1]
        if messages[0]["content"].startswith("Tu évalues"):
            return reponse('{"pertinents": [1]}')
        if outils and dernier["role"] == "user":
            return reponse(appels=[appel("rechercher_documents", requete="cookies conservés durée")])
        if "Passages retrouvés" in dernier.get("content", "") or dernier["role"] == "tool":
            return reponse("Les cookies sont conservés 30 jours [1].")
        return reponse("Je ne sais pas.")

    ressources = Ressources(LLMFactice(scenario), moteur, CATALOGUE, cfg)
    niveau0 = repondre(0, "Durée des cookies ?", ressources)
    assert niveau0.reponse == "Je ne sais pas." and niveau0.passages == [] and niveau0.appels_llm == 1
    niveau1 = repondre(1, "Durée de conservation des cookies ?", ressources)
    assert "[1]" in niveau1.reponse and niveau1.passages[0]["doc_id"] == "legal/cookies"
    niveau2 = repondre(2, "Durée des cookies ?", ressources, chemin_tickets=tmp_path / "t.jsonl")
    assert niveau2.outils[0]["nom"] == "rechercher_documents" and niveau2.appels_llm == 2
    niveau3 = repondre(3, "Durée des cookies ?", ressources, chemin_tickets=tmp_path / "t.jsonl")
    assert niveau3.appels_llm == 3  # une notation en plus
    assert [p["doc_id"] for p in niveau3.passages] == ["legal/cookies"]
    assert niveau3.latence_s >= 0
