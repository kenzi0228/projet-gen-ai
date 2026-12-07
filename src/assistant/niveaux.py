"""Les quatre niveaux du système, derrière une même fonction `repondre`.

Niveau 0 : LLM seul.           Niveau 1 : RAG (recherche hybride, citations).
Niveau 2 : agent outillé.      Niveau 3 : agent avec recherche corrective (CRAG).

Le prompt système, le modèle et la température sont identiques aux quatre
niveaux : un seul élément change d'un niveau au suivant.
"""
from __future__ import annotations

import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .agent import Usage, executer_agent
from .config import chemin
from .crag import recherche_corrective
from .llm import ClientLLM, ErreurLLM
from .outils import BoiteAOutils, charger_catalogue
from .prompts import GABARIT_RAG, SYSTEME, formater_passage
from .recherche import MoteurRecherche

NIVEAUX = (0, 1, 2, 3)
NOMS = {0: "LLM seul", 1: "RAG", 2: "Agent outillé", 3: "Agent + RAG correctif"}


@dataclass
class Ressources:
    client: object
    moteur: MoteurRecherche | None
    catalogue: dict
    cfg: dict

    @classmethod
    def charger(cls, cfg: dict, avec_index: bool = True) -> "Ressources":
        client = ClientLLM(cfg["llm"], cfg["embeddings"])
        moteur = MoteurRecherche.charger(cfg, client) if avec_index else None
        return cls(client, moteur, charger_catalogue(chemin(cfg, "catalogue")), cfg)


@dataclass
class Resultat:
    reponse: str = ""
    passages: list[dict] = field(default_factory=list)  # dans l'ordre des numéros de citation
    outils: list[dict] = field(default_factory=list)
    trace: list[dict] = field(default_factory=list)
    tokens_entree: int = 0
    tokens_sortie: int = 0
    appels_llm: int = 0
    latence_s: float = 0.0
    erreur: str = ""


def refuser(nom: str, arguments: dict) -> bool:
    """Confirmation par défaut : sans utilisateur pour confirmer, rien d'irréversible n'est fait."""
    return False


def repondre(
    niveau: int,
    question: str,
    ressources: Ressources,
    graine: int | None = None,
    confirmer: Callable[[str, dict], bool] = refuser,
    chemin_tickets: Path | None = None,
) -> Resultat:
    """Répond à une question au niveau demandé et mesure tokens et latence."""
    if niveau not in NIVEAUX:
        raise ValueError(f"Niveau inconnu : {niveau}")
    if niveau >= 1 and ressources.moteur is None:
        raise ValueError("Ce niveau a besoin de l'index : lancez scripts/construire_index.py.")
    cfg = ressources.cfg
    client = ressources.client
    usage = Usage()
    resultat = Resultat()
    boite: BoiteAOutils | None = None
    journal_recherche: list[dict] = []
    debut = time.perf_counter()
    try:
        if niveau == 0:
            reponse = client.discuter(
                [{"role": "system", "content": SYSTEME}, {"role": "user", "content": question}], graine=graine
            )
            usage.ajouter(reponse)
            resultat.reponse = reponse.contenu
        elif niveau == 1:
            passages = ressources.moteur.chercher(question)
            texte = "\n\n".join(formater_passage(numero, passage) for numero, passage in enumerate(passages, 1))
            contenu = GABARIT_RAG.format(passages=texte or "(aucun passage trouvé)", question=question)
            reponse = client.discuter(
                [{"role": "system", "content": SYSTEME}, {"role": "user", "content": contenu}], graine=graine
            )
            usage.ajouter(reponse)
            resultat.reponse = reponse.contenu
            resultat.passages = passages
        else:
            if niveau == 2:
                def rechercher(requete: str) -> list[dict]:
                    return ressources.moteur.chercher(requete)
            else:
                def rechercher(requete: str) -> list[dict]:
                    return recherche_corrective(
                        client, ressources.moteur, question, requete, cfg, usage, graine, journal_recherche
                    )
            tickets = chemin_tickets or Path(tempfile.gettempdir()) / "assistant_tickets.jsonl"
            boite = BoiteAOutils(rechercher, ressources.catalogue, tickets, confirmer)
            resultat.reponse, resultat.trace = executer_agent(
                client, question, boite, usage, cfg["agent"]["etapes_max"], graine
            )
    except ErreurLLM as erreur:
        resultat.erreur = str(erreur)
    if boite is not None:  # même après une erreur, on garde ce que l'agent a déjà fait
        resultat.passages = boite.registre
        resultat.outils = boite.journal
        if journal_recherche:
            resultat.trace.append({"recherche_corrective": journal_recherche})
    resultat.latence_s = time.perf_counter() - debut
    resultat.tokens_entree = usage.tokens_entree
    resultat.tokens_sortie = usage.tokens_sortie
    resultat.appels_llm = usage.appels_llm
    return resultat
