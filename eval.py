#!/usr/bin/env python
"""Recalcule chaque chiffre du rapport à partir de results.csv, sans appeler le LLM.

    python eval.py
    python eval.py --variante base --modele qwen2.5:7b

Écrit dans rapport/ : tableau_resultats.md, erreurs.md, essais_notes.csv, resultats.json.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.evaluation import evaluer  # noqa: E402


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--resultats", help="fichier des essais (défaut : results.csv)")
    analyseur.add_argument("--variante", default="base", help="variante du tableau principal")
    analyseur.add_argument("--modele", help="modèle à retenir si results.csv en contient plusieurs")
    analyseur.add_argument("--sortie", help="dossier de sortie (défaut : rapport/)")
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    fichier = Path(arguments.resultats) if arguments.resultats else chemin(cfg, "resultats")
    dossier = Path(arguments.sortie) if arguments.sortie else chemin(cfg, "rapport")
    synthese = evaluer(cfg, fichier, dossier, variante=arguments.variante, modele=arguments.modele)

    print(synthese["texte"])
    controle = synthese["controle"]
    if controle["essais_autre_jeu_de_test"]:
        print(
            f"ATTENTION : {controle['essais_autre_jeu_de_test']} essai(s) ont été réalisés avec une autre "
            "version du jeu de test. Relancez-les avec run_eval.py."
        )
    if controle["passages_inconnus"]:
        print(
            f"ATTENTION : {controle['passages_inconnus']} passage(s) cités dans results.csv sont absents de "
            "l'index actuel. L'index a changé depuis la campagne."
        )
    print(f"Fichiers écrits dans {dossier}")


if __name__ == "__main__":
    main()
