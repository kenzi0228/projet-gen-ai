#!/usr/bin/env python
"""Découpe le corpus en passages et calcule leurs embeddings.

    python scripts/construire_index.py
    python scripts/construire_index.py --sans-embeddings   # BM25 seul, sans Ollama

Écrit data/index/passages.jsonl et data/index/embeddings.npy.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.corpus import charger_pages  # noqa: E402
from assistant.decoupage import decouper, texte_indexe  # noqa: E402
from assistant.llm import ClientLLM  # noqa: E402
from assistant.recherche import normaliser_lignes  # noqa: E402


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--sans-embeddings", action="store_true", help="ne construit que les passages")
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    pages = charger_pages(chemin(cfg, "corpus"))
    reglages = cfg["decoupage"]
    passages = []
    for page in pages:
        passages.extend(decouper(page, reglages["mots_max"], reglages["recouvrement"]))

    fichier_passages = chemin(cfg, "passages")
    fichier_passages.parent.mkdir(parents=True, exist_ok=True)
    with open(fichier_passages, "w", encoding="utf-8") as flux:
        for passage in passages:
            flux.write(json.dumps(passage, ensure_ascii=False) + "\n")
    mots = sum(len(passage["texte"].split()) for passage in passages)
    print(f"{len(pages)} pages, {len(passages)} passages, {mots / max(len(passages), 1):.0f} mots par passage en moyenne.")

    fichier_embeddings = chemin(cfg, "embeddings")
    if arguments.sans_embeddings:
        if fichier_embeddings.exists():
            print(f"Attention : {fichier_embeddings} existe encore et ne correspond peut-être plus aux passages.")
        return

    client = ClientLLM(cfg["llm"], cfg["embeddings"])
    prefixe = cfg["embeddings"].get("prefixe_passage", "")
    textes = [prefixe + texte_indexe(passage) for passage in passages]
    debut = time.perf_counter()
    lot = 64
    vecteurs: list[list[float]] = []
    for position in range(0, len(textes), lot):
        vecteurs.extend(client.plonger(textes[position : position + lot]))
        print(f"  embeddings : {min(position + lot, len(textes))}/{len(textes)}")
    matrice = normaliser_lignes(np.asarray(vecteurs, dtype=np.float32))
    np.save(fichier_embeddings, matrice)
    print(
        f"Embeddings {matrice.shape} calculés avec {cfg['embeddings']['modele']} "
        f"en {time.perf_counter() - debut:.0f} s."
    )
    print("Étape suivante : python scripts/verifier_jeu_de_test.py")


if __name__ == "__main__":
    main()
