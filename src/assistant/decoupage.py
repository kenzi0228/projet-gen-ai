"""Découpage des pages en passages de taille bornée.

Le texte d'une page est une suite de lignes ; une ligne qui commence par "# "
est un titre de section. Un passage ne dépasse pas `mots_max` mots, ne traverse
pas une section quand il est déjà assez long, et reprend les derniers mots du
passage précédent pour ne pas couper une idée en deux.
"""
from __future__ import annotations

from .textes import phrases

MOTS_MIN_AVANT_COUPURE = 60


def _morceler(paragraphe: str, mots_max: int) -> list[str]:
    """Coupe un paragraphe trop long en groupes de phrases."""
    if len(paragraphe.split()) <= mots_max:
        return [paragraphe]
    morceaux: list[str] = []
    courant: list[str] = []
    taille = 0
    for phrase in phrases(paragraphe):
        mots = phrase.split()
        while len(mots) > mots_max:  # phrase interminable : coupe brute
            if courant:
                morceaux.append(" ".join(courant))
                courant, taille = [], 0
            morceaux.append(" ".join(mots[:mots_max]))
            mots = mots[mots_max:]
        if taille + len(mots) > mots_max and courant:
            morceaux.append(" ".join(courant))
            courant, taille = [], 0
        if mots:
            courant.append(" ".join(mots))
            taille += len(mots)
    if courant:
        morceaux.append(" ".join(courant))
    return morceaux


def decouper(page: dict, mots_max: int = 180, recouvrement: int = 30) -> list[dict]:
    """Découpe une page {doc_id, url, titre, texte} en passages numérotés."""
    blocs: list[tuple[str, str]] = []
    section = ""
    for ligne in page["texte"].splitlines():
        ligne = ligne.strip()
        if not ligne:
            continue
        if ligne.startswith("# "):
            section = ligne[2:].strip()
            continue
        for morceau in _morceler(ligne, mots_max):
            blocs.append((section, morceau))

    passages: list[dict] = []
    courant: list[str] = []
    taille = 0
    section_courante = ""
    reprise = ""

    def vider(garder_reprise: bool) -> None:
        nonlocal courant, taille, reprise
        if not courant:
            return
        texte = " ".join(courant)
        passages.append(
            {
                "id": f"{page['doc_id']}#{len(passages):02d}",
                "doc_id": page["doc_id"],
                "url": page["url"],
                "titre": page["titre"],
                "section": section_courante,
                "texte": texte,
            }
        )
        mots = texte.split()
        reprise = " ".join(mots[-recouvrement:]) if garder_reprise and recouvrement and len(mots) > recouvrement else ""
        courant, taille = [], 0

    for section_bloc, morceau in blocs:
        nombre = len(morceau.split())
        change_de_section = section_bloc != section_courante
        if courant and change_de_section and taille >= MOTS_MIN_AVANT_COUPURE:
            vider(garder_reprise=False)
        elif courant and taille + nombre > mots_max:
            vider(garder_reprise=True)
        if not courant:
            section_courante = section_bloc
            if reprise:
                courant.append("… " + reprise)
                taille += len(reprise.split())
                reprise = ""
        courant.append(morceau)
        taille += nombre
    vider(garder_reprise=False)
    return passages


def texte_indexe(passage: dict) -> str:
    """Texte servant à l'indexation : le titre et la section aident la recherche."""
    entete = " — ".join(partie for partie in (passage.get("titre", ""), passage.get("section", "")) if partie)
    return f"{entete}\n{passage['texte']}" if entete else passage["texte"]
