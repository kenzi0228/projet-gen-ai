"""BM25 (Okapi) écrit à la main, sans bibliothèque de recherche.

Score d'un passage D pour une requête Q :

    score(D, Q) = somme sur les termes t de Q de
                  idf(t) * tf(t, D) * (k1 + 1)
                  / (tf(t, D) + k1 * (1 - b + b * |D| / longueur_moyenne))

avec idf(t) = ln((N - df(t) + 0,5) / (df(t) + 0,5) + 1), toujours positif.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Sequence


class BM25:
    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.n = 0
        self.longueurs: list[int] = []
        self.longueur_moyenne = 1.0
        self.index: dict[str, list[tuple[int, int]]] = {}
        self.idf: dict[str, float] = {}

    def indexer(self, corpus: Sequence[Sequence[str]]) -> "BM25":
        """Construit l'index inversé : terme -> [(numéro du passage, fréquence)]."""
        self.n = len(corpus)
        self.longueurs = [len(doc) for doc in corpus]
        self.longueur_moyenne = (sum(self.longueurs) / self.n) if self.n else 1.0
        self.index = {}
        for numero, doc in enumerate(corpus):
            for terme, frequence in Counter(doc).items():
                self.index.setdefault(terme, []).append((numero, frequence))
        self.idf = {
            terme: math.log((self.n - len(liste) + 0.5) / (len(liste) + 0.5) + 1.0)
            for terme, liste in self.index.items()
        }
        return self

    def scores(self, requete: Sequence[str]) -> dict[int, float]:
        """Score BM25 de chaque passage contenant au moins un terme de la requête."""
        resultat: dict[int, float] = defaultdict(float)
        for terme in dict.fromkeys(requete):
            idf = self.idf.get(terme)
            if idf is None:
                continue
            for numero, frequence in self.index[terme]:
                longueur_relative = self.longueurs[numero] / self.longueur_moyenne
                denominateur = frequence + self.k1 * (1 - self.b + self.b * longueur_relative)
                resultat[numero] += idf * frequence * (self.k1 + 1) / denominateur
        return dict(resultat)

    def rechercher(self, requete: Sequence[str], k: int = 10) -> list[tuple[int, float]]:
        """Les k meilleurs passages, du plus pertinent au moins pertinent."""
        classes = sorted(self.scores(requete).items(), key=lambda paire: (-paire[1], paire[0]))
        return classes[:k]
