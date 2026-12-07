"""Normalisation et tokenisation du français, sans dépendance externe.

Ces fonctions servent à la fois à la recherche (BM25) et à l'évaluation
(comparaison des réponses, fidélité), pour que les deux parlent la même langue.
"""
from __future__ import annotations

import re
import unicodedata

MOTS_VIDES = frozenset(
    """
    a afin ai ainsi alors au aucun aucune aussi autre autres aux avec avoir avons
    c ca car ce cela ces cet cette ceux chaque ci comme comment d dans de des du
    donc dont elle elles en encore entre est et etc etre eu eux fait faire faut
    il ils j je l la le les leur leurs lors lui m ma mais me meme mes moi mon n ne
    ni nos notre nous on ont ou par parce pas peu peut plus pour pourquoi qu quand
    que quel quelle quelles quels qui quoi s sa sans se selon ses si son sont sous
    sur t ta te tes toi ton tous tout toute toutes tres tu un une vos votre vous y
    """.split()
)

_MOT = re.compile(r"[a-z0-9]+")
_FIN_DE_PHRASE = re.compile(r"(?<=[.!?])\s+|\n+")


def normaliser(texte: str) -> str:
    """Minuscules, sans accents ni apostrophes, espaces réduits."""
    texte = texte.lower().replace("œ", "oe").replace("æ", "ae")
    texte = unicodedata.normalize("NFKD", texte)
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    texte = re.sub(r"[’'`´]", " ", texte)
    return re.sub(r"\s+", " ", texte).strip()


def raciniser(mot: str) -> str:
    """Racinisation minimale : retire la marque du pluriel (s, x)."""
    if len(mot) > 3 and mot[-1] in "sx" and not mot.isdigit():
        return mot[:-1]
    return mot


def tokeniser(texte: str, garder_mots_vides: bool = False) -> list[str]:
    """Découpe un texte en mots normalisés et racinisés."""
    mots = _MOT.findall(normaliser(texte))
    if not garder_mots_vides:
        mots = [m for m in mots if m not in MOTS_VIDES and (len(m) > 1 or m.isdigit())]
    return [raciniser(m) for m in mots]


def phrases(texte: str) -> list[str]:
    """Découpe un texte en phrases (ponctuation forte ou saut de ligne)."""
    return [p.strip() for p in _FIN_DE_PHRASE.split(texte) if p and p.strip()]


def nombres(texte: str) -> list[str]:
    """Extrait les nombres d'un texte sous une forme comparable (1 200 -> 1200, 9,5 -> 9.5)."""
    texte = normaliser(texte)
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte)
    trouves = re.findall(r"\d+(?:[.,]\d+)?", texte)
    return [n.replace(",", ".") for n in trouves]
