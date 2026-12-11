#!/usr/bin/env python
"""Trace les trois figures du rapport à partir des résultats de l'évaluation.

    python scripts/tracer_resultats.py
    python scripts/tracer_resultats.py --entree rapport/resultats.json --sortie rapport/figures
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assistant.config import preparer_console  # noqa: E402
from assistant.evaluation import LIBELLES_TYPES  # noqa: E402


def pourcentages(niveaux, series, titre, chemin):
    """Trace une barre par valeur disponible, avec une place fixe pour chaque série."""
    figure, axe = plt.subplots(figsize=(9, 5), layout="constrained")
    largeur = 0.8 / len(series)
    for indice, (libelle, valeurs) in enumerate(series.items()):
        decalage = (indice - (len(series) - 1) / 2) * largeur
        positions, hauteurs = [], []
        for niveau, valeur in zip(niveaux, valeurs):
            if valeur is not None:
                positions.append(niveau + decalage)
                hauteurs.append(100 * valeur)
        axe.bar(positions, hauteurs, largeur, label=libelle)
    axe.set(xticks=niveaux, xlabel="Niveau", ylabel="Pourcentage", ylim=(0, 100), title=titre)
    axe.yaxis.set_major_formatter(PercentFormatter(100, decimals=0, symbol=" %"))
    axe.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False)
    figure.savefig(chemin, dpi=160)
    plt.close(figure)


def tracer(entree: Path, sortie: Path) -> list[Path]:
    """Lit les agrégats par niveau et renvoie les chemins des trois PNG."""
    resultats = json.loads(entree.read_text(encoding="utf-8"))
    mesures = {int(n): valeurs for n, valeurs in resultats["niveaux"].items() if valeurs is not None}
    niveaux = sorted(mesures)
    sortie.mkdir(parents=True, exist_ok=True)
    exactitude = sortie / "exactitude_par_niveau.png"
    cout = sortie / "cout_par_niveau.png"
    qualite = sortie / "qualite_rag.png"

    series = {"Globale": [mesures[n].get("exactitude") for n in niveaux]}
    for cle, libelle in LIBELLES_TYPES.items():
        series[libelle.capitalize()] = [(mesures[n].get("exactitude_par_type") or {}).get(cle) for n in niveaux]
    pourcentages(niveaux, series, "Exactitude globale et par type de cas", exactitude)

    figure, (tokens, latence) = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for n in niveaux:
        entree_tokens = mesures[n].get("tokens_entree")
        sortie_tokens = mesures[n].get("tokens_sortie")
        if entree_tokens is not None and sortie_tokens is not None:
            tokens.bar(n, entree_tokens + sortie_tokens, color="tab:blue")
        mediane = mesures[n].get("latence_mediane")
        if mediane is not None:
            latence.bar(n, mediane, color="tab:orange")
    tokens.set(title="Tokens moyens par demande", ylabel="Tokens (entrée + sortie)")
    latence.set(title="Latence médiane par demande", ylabel="Secondes")
    for axe in (tokens, latence):
        axe.set(xticks=niveaux, xlabel="Niveau")
    figure.savefig(cout, dpi=160)
    plt.close(figure)

    niveaux_rag = [n for n in niveaux if 1 <= n <= 3]
    indicateurs = {
        "Recall@k des passages": "rappel",
        "Réponses avec citation": "reponses_citees",
        "Citations correctes": "precision_citations",
        "Fidélité lexicale": "fidelite",
    }
    series = {libelle: [mesures[n].get(cle) for n in niveaux_rag] for libelle, cle in indicateurs.items()}
    pourcentages(niveaux_rag, series, "Qualité de la recherche et des réponses", qualite)
    return [exactitude, cout, qualite]


def main() -> None:
    preparer_console()
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--entree", type=Path, default=Path("rapport/resultats.json"))
    analyseur.add_argument("--sortie", type=Path, default=Path("rapport/figures"))
    arguments = analyseur.parse_args()
    for chemin in tracer(arguments.entree, arguments.sortie):
        print(chemin)


if __name__ == "__main__":
    main()
