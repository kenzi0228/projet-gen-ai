"""Chargement de la configuration (config.toml) avec des valeurs par défaut."""
from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any

try:  # Python 3.11 et plus
    import tomllib
except ModuleNotFoundError:  # Python 3.9 et 3.10
    import tomli as tomllib  # type: ignore[no-redef]

RACINE = Path(__file__).resolve().parents[2]

DEFAUTS: dict[str, Any] = {
    "llm": {
        "fournisseur": "ollama",  # "ollama" ou "openai" (toute API compatible OpenAI)
        "url": "http://localhost:11434",
        "modele": "qwen2.5:3b",
        "temperature": 0.3,
        "num_ctx": 8192,
        "max_tokens": 800,
        "delai_s": 900,
        "cle_api_env": "LLM_API_KEY",
        "parametre_graine": "seed",
    },
    "embeddings": {
        "fournisseur": "ollama",
        "url": "http://localhost:11434",
        "modele": "bge-m3",
        "lot": 16,
        "cle_api_env": "LLM_API_KEY",
        "prefixe_requete": "",
        "prefixe_passage": "",
    },
    "recherche": {
        "mode": "hybride",  # "hybride", "bm25" ou "dense"
        "k": 5,
        "k_candidats": 30,
        "rrf_k0": 60,
        "bm25_k1": 1.5,
        "bm25_b": 0.75,
    },
    "decoupage": {"mots_max": 180, "recouvrement": 30},
    "agent": {"etapes_max": 8},
    "crag": {"seuil_pertinents": 1, "reformulations_max": 1},
    "evaluation": {"graines": [1, 2, 3]},
    "cout": {"prix_entree_par_million": 0.0, "prix_sortie_par_million": 0.0, "devise": "EUR"},
    "collecte": {
        "sitemap": "https://moodwork.com/sitemap.xml",
        "exclure": ["/en", "/a-propos/contact", "/plan-du-site", "/admin", "/api"],
        "pause_s": 1.0,
        "agent_utilisateur": "ProjetECE-IAGenerative/1.0 (projet pedagogique, collecte ponctuelle)",
    },
    "chemins": {
        "corpus": "data/corpus/pages.jsonl",
        "manifeste": "data/corpus/manifeste.json",
        "passages": "data/index/passages.jsonl",
        "embeddings": "data/index/embeddings.npy",
        "catalogue": "data/catalogue.json",
        "tickets": "data/tickets.jsonl",
        "jeu_de_test": "jeu_de_test/cas.jsonl",
        "resultats": "results.csv",
        "rapport": "rapport",
    },
}


def _fusionner(base: dict, ajout: dict) -> dict:
    for cle, valeur in ajout.items():
        if isinstance(valeur, dict) and isinstance(base.get(cle), dict):
            _fusionner(base[cle], valeur)
        else:
            base[cle] = valeur
    return base


def charger_config(chemin: str | os.PathLike | None = None) -> dict[str, Any]:
    """Lit config.toml (ou le fichier donné) par-dessus les valeurs par défaut."""
    cfg = copy.deepcopy(DEFAUTS)
    fichier = Path(chemin or os.environ.get("ASSISTANT_CONFIG") or RACINE / "config.toml")
    if fichier.exists():
        with open(fichier, "rb") as flux:
            _fusionner(cfg, tomllib.load(flux))
    return cfg


def preparer_console() -> None:
    """Force l'UTF-8 en sortie : la console Windows ne sait pas tout afficher par défaut."""
    import sys

    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def chemin(cfg: dict[str, Any], nom: str) -> Path:
    """Chemin absolu d'un fichier du projet déclaré dans [chemins]."""
    valeur = Path(cfg["chemins"][nom])
    return valeur if valeur.is_absolute() else RACINE / valeur
