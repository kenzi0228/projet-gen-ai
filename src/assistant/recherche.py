"""Recherche hybride : BM25 et embeddings, fusionnés par RRF."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .bm25 import BM25
from .config import chemin
from .decoupage import texte_indexe
from .fusion import fusion_rrf
from .textes import tokeniser


def charger_passages(fichier: Path) -> list[dict]:
    with open(fichier, encoding="utf-8") as flux:
        return [json.loads(ligne) for ligne in flux if ligne.strip()]


def normaliser_lignes(matrice: np.ndarray) -> np.ndarray:
    normes = np.linalg.norm(matrice, axis=1, keepdims=True)
    normes[normes == 0] = 1.0
    return (matrice / normes).astype(np.float32)


class MoteurRecherche:
    """Index en mémoire des passages, interrogeable en BM25, en dense ou en hybride."""

    def __init__(self, passages: list[dict], embeddings: np.ndarray | None, client, cfg: dict) -> None:
        self.passages = passages
        self.embeddings = embeddings
        self.client = client
        self.cfg = cfg
        reglages = cfg["recherche"]
        self.bm25 = BM25(k1=reglages["bm25_k1"], b=reglages["bm25_b"]).indexer(
            [tokeniser(texte_indexe(passage)) for passage in passages]
        )

    @classmethod
    def charger(cls, cfg: dict, client) -> "MoteurRecherche":
        passages = charger_passages(chemin(cfg, "passages"))
        fichier_embeddings = chemin(cfg, "embeddings")
        embeddings = None
        if fichier_embeddings.exists():
            embeddings = np.load(fichier_embeddings)
            if embeddings.shape[0] != len(passages):
                raise ValueError(
                    "Les embeddings ne correspondent plus aux passages : relancez scripts/construire_index.py."
                )
        return cls(passages, embeddings, client, cfg)

    def _classement_bm25(self, requete: str, k: int) -> list[int]:
        return [numero for numero, _ in self.bm25.rechercher(tokeniser(requete), k)]

    def _classement_dense(self, requete: str, k: int) -> list[int]:
        if self.embeddings is None:
            raise ValueError("Index dense absent : lancez scripts/construire_index.py.")
        prefixe = self.cfg["embeddings"].get("prefixe_requete", "")
        vecteur = np.asarray(self.client.plonger([prefixe + requete])[0], dtype=np.float32)
        norme = float(np.linalg.norm(vecteur)) or 1.0
        similarites = self.embeddings @ (vecteur / norme)
        ordre = np.argsort(-similarites, kind="stable")[:k]
        return [int(numero) for numero in ordre]

    def chercher(self, requete: str, k: int | None = None, mode: str | None = None) -> list[dict]:
        """Les k meilleurs passages pour une requête, avec leur rang dans chaque classement."""
        reglages = self.cfg["recherche"]
        k = k or reglages["k"]
        mode = mode or reglages["mode"]
        candidats = reglages["k_candidats"]
        rangs_bm25: dict[int, int] = {}
        rangs_dense: dict[int, int] = {}
        if mode in ("bm25", "hybride"):
            rangs_bm25 = {numero: rang for rang, numero in enumerate(self._classement_bm25(requete, candidats), 1)}
        if mode in ("dense", "hybride"):
            rangs_dense = {numero: rang for rang, numero in enumerate(self._classement_dense(requete, candidats), 1)}
        if mode == "bm25":
            fusion = [(numero, 0.0) for numero in rangs_bm25]
        elif mode == "dense":
            fusion = [(numero, 0.0) for numero in rangs_dense]
        elif mode == "hybride":
            fusion = fusion_rrf([list(rangs_bm25), list(rangs_dense)], k0=reglages["rrf_k0"])
        else:
            raise ValueError(f"Mode de recherche inconnu : {mode}")
        resultats = []
        for numero, score in fusion[:k]:
            passage = dict(self.passages[numero])
            passage["rang_bm25"] = rangs_bm25.get(numero)
            passage["rang_dense"] = rangs_dense.get(numero)
            passage["score_rrf"] = round(float(score), 6)
            resultats.append(passage)
        return resultats
