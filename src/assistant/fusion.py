"""Fusion de classements par Reciprocal Rank Fusion (RRF), écrite à la main.

Chaque classement vote pour un passage avec un poids 1 / (k0 + rang).
Un passage bien classé par BM25 et par les embeddings passe devant un passage
très bien classé par un seul des deux.
"""
from __future__ import annotations

from typing import Hashable, Sequence


def fusion_rrf(classements: Sequence[Sequence[Hashable]], k0: int = 60) -> list[tuple[Hashable, float]]:
    """Fusionne plusieurs classements (listes d'identifiants, meilleur en premier)."""
    scores: dict[Hashable, float] = {}
    for classement in classements:
        for rang, identifiant in enumerate(classement, start=1):
            scores[identifiant] = scores.get(identifiant, 0.0) + 1.0 / (k0 + rang)
    # Le tri est stable : à score égal, l'ordre de première apparition est conservé.
    return sorted(scores.items(), key=lambda paire: -paire[1])
