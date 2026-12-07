#!/usr/bin/env python
"""Démonstration en ligne de commande, pour la vidéo et les essais à la main.

    python scripts/demo.py --niveau 2                     # conversation avec un niveau
    python scripts/demo.py --question "Que voit l'employeur ?"   # la même question aux quatre niveaux
    python scripts/demo.py --question "..." --niveaux 1 3

Au niveau 2 et 3, la création d'un ticket demande votre confirmation au clavier.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.niveaux import NIVEAUX, NOMS, Ressources, repondre  # noqa: E402


def confirmer_au_clavier(nom: str, arguments: dict) -> bool:
    print("\n  Action irréversible demandée : création d'un ticket")
    for cle, valeur in arguments.items():
        print(f"    {cle} : {valeur}")
    return input("  Confirmer ? [o/N] ").strip().lower() in ("o", "oui", "y", "yes")


def afficher(niveau: int, question: str, ressources: Ressources, graine: int) -> None:
    print(f"\n{'=' * 78}\nNiveau {niveau} · {NOMS[niveau]}\n{'=' * 78}")
    resultat = repondre(
        niveau,
        question,
        ressources,
        graine=graine,
        confirmer=confirmer_au_clavier,
        chemin_tickets=chemin(ressources.cfg, "tickets"),
    )
    if resultat.erreur:
        print(f"Erreur : {resultat.erreur}")
        return
    for etape in resultat.trace:
        if etape.get("outil"):
            print(f"  [étape {etape['etape']}] {etape['outil']}({etape['arguments']})")
        for recherche in etape.get("recherche_corrective", []):
            print(
                f"  [recherche corrective] « {recherche['requete']} » : "
                f"{len(recherche['gardes'])} passage(s) gardé(s) sur {len(recherche['candidats'])}"
            )
    print(f"\n{resultat.reponse}\n")
    for numero, passage in enumerate(resultat.passages, start=1):
        print(f"  [{numero}] {passage.get('titre', '')} · {passage.get('url', '')}")
    print(
        f"\n  {resultat.tokens_entree} tokens en entrée, {resultat.tokens_sortie} en sortie, "
        f"{resultat.appels_llm} appel(s) au LLM, {resultat.latence_s:.1f} s"
    )


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--niveau", type=int, choices=NIVEAUX, help="niveau pour une conversation")
    analyseur.add_argument("--niveaux", type=int, nargs="+", choices=NIVEAUX, help="niveaux à comparer sur une question")
    analyseur.add_argument("--question", help="question posée une fois à chaque niveau")
    analyseur.add_argument("--graine", type=int, default=1)
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    niveaux = arguments.niveaux or ([arguments.niveau] if arguments.niveau is not None else list(NIVEAUX))
    ressources = Ressources.charger(cfg, avec_index=any(niveau >= 1 for niveau in niveaux))

    if arguments.question:
        for niveau in niveaux:
            afficher(niveau, arguments.question, ressources, arguments.graine)
        return

    niveau = niveaux[0] if arguments.niveau is not None else 2
    print(f"Niveau {niveau} · {NOMS[niveau]}. Ligne vide pour quitter.")
    while True:
        question = input("\nVous : ").strip()
        if not question:
            break
        afficher(niveau, question, ressources, arguments.graine)


if __name__ == "__main__":
    main()
