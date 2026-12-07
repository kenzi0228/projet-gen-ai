#!/usr/bin/env python
"""Contrôle le jeu de test et le catalogue contre le corpus collecté.

À lancer après la collecte et AVANT le premier essai du niveau 1 :

    python scripts/verifier_jeu_de_test.py
    python scripts/verifier_jeu_de_test.py --sans-reponse   # montre ce que le corpus dit des cas sans réponse

Vérifie que :
- le jeu compte 40 cas (20 documents, 10 multi-étapes, 5 sans réponse, 5 ambigus) ;
- chaque passage attendu existe bien dans l'index (bonne page, ancres présentes) ;
- chaque élément de réponse attendu figure dans les pages citées, sauf résultat calculé ;
- chaque fiche du catalogue est confirmée par sa page source.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.bm25 import BM25  # noqa: E402
from assistant.campagne import charger_cas  # noqa: E402
from assistant.config import charger_config, chemin, preparer_console  # noqa: E402
from assistant.decoupage import texte_indexe  # noqa: E402
from assistant.evaluation import charger_textes  # noqa: E402
from assistant.metriques import TYPES, compacter, contient, correspond, meme_page  # noqa: E402
from assistant.outils import CATEGORIES, charger_catalogue  # noqa: E402
from assistant.textes import tokeniser  # noqa: E402

REPARTITION = {"documents": 20, "multi": 10, "sans_reponse": 5, "ambigu": 5}


def sources(attendu) -> list[dict]:
    return attendu if isinstance(attendu, list) else [attendu]


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--sans-reponse", action="store_true", help="affiche les passages proches des cas sans réponse")
    analyseur.add_argument("--config", help="fichier de configuration (défaut : config.toml)")
    arguments = analyseur.parse_args()

    cfg = charger_config(arguments.config)
    cas = charger_cas(chemin(cfg, "jeu_de_test"))
    textes = charger_textes(cfg)
    passages = [passage for identifiant, passage in textes.items() if not identifiant.startswith("catalogue:")]
    if not passages:
        raise SystemExit("Index absent : lancez scripts/collecter_corpus.py puis scripts/construire_index.py.")
    problemes: list[str] = []

    # Structure
    repartition = Counter(un_cas["type"] for un_cas in cas)
    if dict(repartition) != REPARTITION:
        problemes.append(f"Répartition {dict(repartition)} au lieu de {REPARTITION}.")
    identifiants = [un_cas["id"] for un_cas in cas]
    if len(set(identifiants)) != len(identifiants):
        problemes.append("Identifiants de cas en double.")
    for un_cas in cas:
        if un_cas["type"] not in TYPES:
            problemes.append(f"{un_cas['id']} : type inconnu {un_cas['type']}.")
        for groupe in un_cas.get("attendus", []):
            for variante in groupe:
                if variante.startswith("re:"):
                    try:
                        re.compile(variante[3:])
                    except re.error as erreur:
                        problemes.append(f"{un_cas['id']} : expression régulière invalide {variante} ({erreur}).")

    # Passages attendus et éléments de réponse
    for un_cas in cas:
        pages_citees: list[str] = []
        for numero, attendu in enumerate(un_cas.get("passages", []), start=1):
            if not any(correspond(passage, attendu) for passage in textes.values()):
                problemes.append(f"{un_cas['id']} : passage attendu n° {numero} introuvable dans l'index ({attendu}).")
            for source in sources(attendu):
                pages_citees.append(source["doc"])
        if un_cas["type"] in ("documents", "multi") and not un_cas.get("resultat_calcule"):
            texte_pages = " ".join(
                texte_indexe(passage)
                for passage in textes.values()
                if any(meme_page(passage["doc_id"], motif) for motif in pages_citees)
            )
            for groupe in un_cas.get("attendus", []):
                if not any(contient(texte_pages, variante) for variante in groupe):
                    problemes.append(f"{un_cas['id']} : aucun des éléments {groupe} ne figure dans les pages citées.")

    # Catalogue
    catalogue = charger_catalogue(chemin(cfg, "catalogue"))
    for categorie in CATEGORIES:
        for fiche in catalogue.get(categorie, []):
            texte_source = compacter(
                " ".join(texte_indexe(passage) for passage in passages if passage["doc_id"] == fiche["source"])
            )
            if not texte_source:
                problemes.append(f"Catalogue {fiche['id']} : page source {fiche['source']} absente du corpus.")
                continue
            for ancre in fiche.get("ancres", []):
                if compacter(ancre) not in texte_source:
                    problemes.append(f"Catalogue {fiche['id']} : « {ancre} » absent de {fiche['source']}.")

    # Cas sans réponse : à relire par un humain
    if arguments.sans_reponse:
        bm25 = BM25().indexer([tokeniser(texte_indexe(passage)) for passage in passages])
        for un_cas in cas:
            if un_cas["type"] != "sans_reponse":
                continue
            print(f"\n{un_cas['id']} · {un_cas['question']}")
            for numero, _ in bm25.rechercher(tokeniser(un_cas["question"]), 3):
                passage = passages[numero]
                print(f"  - {passage['id']} : {passage['texte'][:220]}…")

    print(f"\n{len(cas)} cas, {len(passages)} passages, {len(textes) - len(passages)} fiches de catalogue.")
    if problemes:
        print(f"{len(problemes)} point(s) à corriger avant de lancer le niveau 1 :")
        for probleme in problemes:
            print(f"  - {probleme}")
        raise SystemExit(1)
    print("Jeu de test et catalogue cohérents avec le corpus.")


if __name__ == "__main__":
    main()
