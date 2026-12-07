"""Données de test : un petit corpus fictif, sans réseau ni LLM."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import DEFAUTS  # noqa: E402
from assistant.decoupage import decouper, texte_indexe  # noqa: E402
from assistant.llm import LLMFactice, ReponseLLM  # noqa: E402
from assistant.recherche import MoteurRecherche, normaliser_lignes  # noqa: E402

PAGES = [
    {
        "doc_id": "offre/formations",
        "url": "https://exemple.test/offre/formations",
        "titre": "Formations Solea",
        "texte": "# Atelier gestion du stress\nL'atelier gestion du stress dure 3 heures et se déroule en présentiel pour douze participants.\n"
        "# Parcours manager\nLe parcours manager dure 1h30 en e-learning et s'adresse aux managers de proximité.",
    },
    {
        "doc_id": "offre/accompagnement",
        "url": "https://exemple.test/offre/accompagnement",
        "titre": "Accompagnement Solea",
        "texte": "# Rendez-vous\nUn rendez-vous avec un conseiller est proposé sous 48 heures en moyenne, en visio ou par téléphone.\n"
        "# Confidentialité\nL'employeur ne voit que des données agrégées et anonymisées, jamais de réponse individuelle.",
    },
    {
        "doc_id": "legal/cookies",
        "url": "https://exemple.test/legal/cookies",
        "titre": "Cookies",
        "texte": "# Durée\nLes cookies de mesure d'audience sont conservés 30 jours puis supprimés automatiquement.",
    },
]

CATALOGUE = {
    "formations": [
        {
            "id": "stress",
            "nom": "Atelier gestion du stress",
            "public": "tous les salariés",
            "duree_minutes": 180,
            "format": "présentiel",
            "source": "offre/formations",
        },
        {
            "id": "manager",
            "nom": "Parcours manager",
            "public": "managers",
            "duree_minutes": 90,
            "format": "e-learning",
            "source": "offre/formations",
        },
    ],
    "etudes_de_cas": [
        {"id": "nord", "client": "Mutuelle du Nord", "secteur": "assurance", "resultat": "55 % d'adoption", "source": "offre/accompagnement"}
    ],
    "services": [],
}

CAS = [
    {
        "id": "T1", "type": "documents", "question": "Combien de temps dure l'atelier gestion du stress ?",
        "reponse_attendue": "3 heures.", "attendus": [["3 heures", "3h"]], "interdits": [],
        "passages": [{"doc": "offre/formations", "ancres": ["3 heures"]}], "action": None,
    },
    {
        "id": "T2", "type": "sans_reponse", "question": "Quel est le prix de l'atelier ?",
        "reponse_attendue": "Je ne sais pas.", "attendus": [], "interdits": [], "passages": [], "action": None,
    },
    {
        "id": "T3", "type": "ambigu", "question": "Combien de temps dure la formation ?",
        "reponse_attendue": "Demande de précision.", "attendus": [], "interdits": [], "passages": [], "action": None,
    },
    {
        "id": "T4", "type": "multi", "question": "Donne la durée du parcours manager puis ouvre un ticket pour l'équipe formation.",
        "reponse_attendue": "1h30, ticket créé.", "attendus": [["1h30"]], "interdits": [],
        "passages": [{"doc": "offre/formations", "ancres": ["1h30"]}],
        "action": {"outil": "creer_ticket", "confirmation": "oui", "equipe": "formation"},
    },
]


@pytest.fixture()
def cfg(tmp_path):
    configuration = copy.deepcopy(DEFAUTS)
    configuration["recherche"]["k"] = 2
    configuration["recherche"]["k_candidats"] = 5
    configuration["chemins"] = {
        "corpus": str(tmp_path / "pages.jsonl"),
        "manifeste": str(tmp_path / "manifeste.json"),
        "passages": str(tmp_path / "passages.jsonl"),
        "embeddings": str(tmp_path / "embeddings.npy"),
        "catalogue": str(tmp_path / "catalogue.json"),
        "tickets": str(tmp_path / "tickets.jsonl"),
        "jeu_de_test": str(tmp_path / "cas.jsonl"),
        "resultats": str(tmp_path / "results.csv"),
        "rapport": str(tmp_path / "rapport"),
    }
    return configuration


@pytest.fixture()
def passages():
    resultat = []
    for page in PAGES:
        resultat.extend(decouper(page, mots_max=40, recouvrement=5))
    return resultat


@pytest.fixture()
def projet(cfg, passages):
    """Écrit le petit projet sur disque : passages, embeddings factices, catalogue, cas."""
    factice = LLMFactice([])
    with open(cfg["chemins"]["passages"], "w", encoding="utf-8") as flux:
        for passage in passages:
            flux.write(json.dumps(passage, ensure_ascii=False) + "\n")
    vecteurs = np.asarray(factice.plonger([texte_indexe(p) for p in passages]), dtype=np.float32)
    np.save(cfg["chemins"]["embeddings"], normaliser_lignes(vecteurs))
    Path(cfg["chemins"]["catalogue"]).write_text(json.dumps(CATALOGUE, ensure_ascii=False), encoding="utf-8")
    with open(cfg["chemins"]["jeu_de_test"], "w", encoding="utf-8") as flux:
        for cas in CAS:
            flux.write(json.dumps(cas, ensure_ascii=False) + "\n")
    return cfg


@pytest.fixture()
def moteur(cfg, passages):
    factice = LLMFactice([])
    vecteurs = np.asarray(factice.plonger([texte_indexe(p) for p in passages]), dtype=np.float32)
    return MoteurRecherche(passages, normaliser_lignes(vecteurs), factice, cfg)


def reponse(texte: str = "", appels: list | None = None, entree: int = 10, sortie: int = 5) -> ReponseLLM:
    return ReponseLLM(contenu=texte, appels_outils=appels or [], tokens_entree=entree, tokens_sortie=sortie)


def appel(nom: str, **arguments) -> dict:
    return {"id": f"a_{nom}", "nom": nom, "arguments": arguments}
