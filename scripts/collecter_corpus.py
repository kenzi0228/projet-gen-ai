#!/usr/bin/env python
"""Collecte les pages publiques listées par le sitemap et écrit data/corpus/pages.jsonl.

    python scripts/collecter_corpus.py
    python scripts/collecter_corpus.py --limite 10   # essai rapide

La collecte respecte robots.txt et marque une pause entre deux pages.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.corpus import collecter  # noqa: E402


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--limite", type=int, help="nombre maximal de pages (pour un essai)")
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    resume = collecter(cfg, chemin(cfg, "corpus"), chemin(cfg, "manifeste"), limite=arguments.limite)
    print(f"{resume['pages']} pages, {resume['mots']} mots, {len(resume['echecs'])} échec(s).")
    for echec in resume["echecs"]:
        print(f"  échec : {echec['url']} ({echec['erreur']})")
    ecartees = resume["pages_ecartees_car_trop_courtes"]
    if ecartees:
        print(f"{len(ecartees)} page(s) écartée(s), moins de 30 mots de texte (détail dans le manifeste).")
    print("Étape suivante : python scripts/construire_index.py")


if __name__ == "__main__":
    main()
