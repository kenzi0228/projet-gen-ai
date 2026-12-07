"""Niveau 3 : recherche corrective (CRAG).

Seul changement par rapport au niveau 2 : l'outil de recherche ne renvoie plus
directement ses k meilleurs passages. Le LLM note d'abord leur pertinence ; si
trop peu sont utiles, il reformule la requête et la recherche est relancée ;
seuls les passages jugés utiles sont transmis à l'agent. Si aucun ne l'est,
l'agent est prévenu, ce qui l'incite à s'abstenir.
"""
from __future__ import annotations

import json
import re

from .agent import Usage, _objets_json
from .prompts import NOTATION, NOTATION_SYSTEME, REFORMULATION, formater_passage


def lire_pertinents(contenu: str, nombre: int) -> list[int] | None:
    """Lit {"pertinents": [...]} dans la réponse du LLM ; None si illisible."""
    for brut in [contenu] + _objets_json(contenu or ""):
        try:
            objet = json.loads(brut)
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(objet, dict) and isinstance(objet.get("pertinents"), list):
            numeros = []
            for valeur in objet["pertinents"]:
                try:
                    numero = int(valeur)
                except (TypeError, ValueError):
                    continue
                if 1 <= numero <= nombre and numero not in numeros:
                    numeros.append(numero)
            return numeros
    return None


def noter(client, question: str, requete: str, passages: list[dict], usage: Usage, graine: int | None) -> tuple[list[dict], bool]:
    """Garde les passages jugés utiles. Renvoie (passages gardés, notation lisible)."""
    if not passages:
        return [], True
    texte = "\n\n".join(formater_passage(numero, passage) for numero, passage in enumerate(passages, 1))
    messages = [
        {"role": "system", "content": NOTATION_SYSTEME},
        {"role": "user", "content": NOTATION.format(question=question, requete=requete, passages=texte)},
    ]
    reponse = client.discuter(messages, graine=graine, temperature=0.0, sortie_json=True)
    usage.ajouter(reponse)
    numeros = lire_pertinents(reponse.contenu, len(passages))
    if numeros is None:  # notation illisible : on ne jette rien
        return list(passages), False
    return [passages[numero - 1] for numero in numeros], True


def reformuler(client, requete: str, usage: Usage, graine: int | None) -> str:
    messages = [{"role": "user", "content": REFORMULATION.format(requete=requete)}]
    reponse = client.discuter(messages, graine=graine, temperature=0.0)
    usage.ajouter(reponse)
    lignes = [ligne.strip() for ligne in (reponse.contenu or "").splitlines() if ligne.strip()]
    nouvelle = re.sub(r"^[\"'«» ]+|[\"'«» ]+$", "", lignes[0]) if lignes else ""
    return nouvelle or requete


def recherche_corrective(
    client,
    moteur,
    question: str,
    requete: str,
    cfg: dict,
    usage: Usage,
    graine: int | None = None,
    journal: list[dict] | None = None,
) -> list[dict]:
    """Recherche, notation, puis reformulation et nouvelle recherche si nécessaire."""
    k = cfg["recherche"]["k"]
    seuil = cfg["crag"]["seuil_pertinents"]
    reformulations = cfg["crag"]["reformulations_max"]
    gardes: list[dict] = []
    vus: set[str] = set()
    requete_courante = requete
    for tentative in range(reformulations + 1):
        candidats = [passage for passage in moteur.chercher(requete_courante, k) if passage["id"] not in vus]
        vus.update(passage["id"] for passage in candidats)
        pertinents, lisible = noter(client, question, requete_courante, candidats, usage, graine)
        gardes.extend(pertinents)
        if journal is not None:
            journal.append(
                {
                    "requete": requete_courante,
                    "candidats": [passage["id"] for passage in candidats],
                    "gardes": [passage["id"] for passage in pertinents],
                    "notation_lisible": lisible,
                }
            )
        if len(gardes) >= seuil or tentative == reformulations:
            break
        requete_courante = reformuler(client, requete, usage, graine)
    return gardes[:k]
