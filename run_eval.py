#!/usr/bin/env python
"""Fait tourner les niveaux sur le jeu de test : une ligne par essai dans results.csv.

    python run_eval.py                      # les quatre niveaux, trois essais par cas
    python run_eval.py --niveaux 0 1        # seulement les niveaux 0 et 1
    python run_eval.py --niveaux 1 --mode bm25 --variante bm25   # une variante du niveau 1

Une campagne interrompue reprend où elle s'est arrêtée : les essais déjà
présents dans results.csv ne sont pas refaits (sauf avec --forcer).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from assistant.campagne import charger_cas, empreinte, lancer  # noqa: E402
from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.niveaux import NIVEAUX, Ressources  # noqa: E402


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--niveaux", type=int, nargs="+", default=list(NIVEAUX), choices=NIVEAUX)
    analyseur.add_argument("--cas", nargs="+", help="identifiants de cas à lancer (défaut : tous)")
    analyseur.add_argument("--essais", type=int, help="nombre d'essais par cas (défaut : une graine par essai)")
    analyseur.add_argument("--variante", default="base", help="nom de la variante écrit dans results.csv")
    analyseur.add_argument("--mode", choices=["hybride", "bm25", "dense"], help="mode de recherche de la variante")
    analyseur.add_argument("--k", type=int, help="nombre de passages transmis au LLM pour la variante")
    analyseur.add_argument("--resultats", help="fichier des essais (défaut : results.csv)")
    analyseur.add_argument("--forcer", action="store_true", help="refaire les essais déjà présents")
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    if (arguments.mode or arguments.k) and arguments.variante == "base":
        analyseur.error("--mode et --k définissent une variante : donnez-lui un nom avec --variante.")
    if arguments.mode:
        cfg["recherche"]["mode"] = arguments.mode
    if arguments.k:
        cfg["recherche"]["k"] = arguments.k

    fichier_cas = chemin(cfg, "jeu_de_test")
    cas = charger_cas(fichier_cas)
    if arguments.cas:
        cas = [un_cas for un_cas in cas if un_cas["id"] in set(arguments.cas)]
    if not cas:
        analyseur.error("Aucun cas à lancer.")

    ressources = Ressources.charger(cfg, avec_index=any(niveau >= 1 for niveau in arguments.niveaux))
    fichier = Path(arguments.resultats) if arguments.resultats else chemin(cfg, "resultats")
    realises = lancer(
        ressources,
        cas,
        sorted(arguments.niveaux),
        fichier,
        empreinte(fichier_cas),
        variante=arguments.variante,
        essais=arguments.essais,
        forcer=arguments.forcer,
    )
    print(f"{realises} essai(s) réalisés, résultats dans {fichier}. Lancez ensuite : python eval.py")


if __name__ == "__main__":
    main()
