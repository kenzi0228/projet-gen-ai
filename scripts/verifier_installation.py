#!/usr/bin/env python
"""Vérifie que tout est prêt : Ollama joignable, modèles présents, appel d'outil fonctionnel.

    python scripts/verifier_installation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.llm import ClientLLM, ErreurLLM  # noqa: E402
from assistant.outils import SPECIFICATIONS  # noqa: E402


def main() -> None:
    preparer_console()
    cfg = charger_config()
    llm, emb = cfg["llm"], cfg["embeddings"]
    correct = True

    if llm["fournisseur"] == "ollama":
        try:
            installes = [m["name"] for m in requests.get(llm["url"].rstrip("/") + "/api/tags", timeout=10).json()["models"]]
        except (requests.RequestException, KeyError, ValueError) as erreur:
            raise SystemExit(f"Ollama injoignable sur {llm['url']} : {erreur}\nLancez Ollama, puis recommencez.")
        print(f"Ollama joignable, {len(installes)} modèle(s) installé(s).")
        for modele in (llm["modele"], emb["modele"]):
            present = any(nom == modele or nom.split(":")[0] == modele for nom in installes)
            print(f"  {'OK ' if present else 'ABSENT'} {modele}" + ("" if present else f"  ->  ollama pull {modele}"))
            correct = correct and present
        if not correct:
            raise SystemExit("Installez les modèles manquants, puis recommencez.")

    client = ClientLLM(llm, emb)
    try:
        reponse = client.discuter([{"role": "user", "content": "Réponds par le seul mot : prêt"}], graine=1)
        print(f"Conversation : « {reponse.contenu[:60]} » ({reponse.tokens_entree} + {reponse.tokens_sortie} tokens, {reponse.latence_s:.1f} s)")
        reponse = client.discuter(
            [{"role": "user", "content": "Utilise l'outil de calcul pour me dire combien font 12 * 7."}],
            outils=SPECIFICATIONS,
            graine=1,
        )
        noms = [appel["nom"] for appel in reponse.appels_outils]
        if "calculer" in noms:
            print(f"Appel d'outil : OK ({reponse.appels_outils[0]['arguments']})")
        else:
            correct = False
            print(f"Appel d'outil : le modèle n'a pas appelé « calculer » (réponse : {reponse.contenu[:120]!r}).")
            print("  Choisissez un modèle qui gère les outils (par exemple qwen2.5:7b, llama3.1:8b, mistral-nemo).")
        vecteur = client.plonger(["test"])[0]
        print(f"Embeddings : OK (dimension {len(vecteur)})")
    except ErreurLLM as erreur:
        raise SystemExit(f"Échec : {erreur}")

    for nom in ("corpus", "passages", "embeddings", "jeu_de_test", "catalogue"):
        fichier = chemin(cfg, nom)
        print(f"  {'présent' if fichier.exists() else 'absent '} {cfg['chemins'][nom]}")
    print("Tout est prêt." if correct else "À corriger avant de lancer l'évaluation.")


if __name__ == "__main__":
    main()
