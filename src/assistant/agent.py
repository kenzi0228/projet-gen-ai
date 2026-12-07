"""Boucle d'agent écrite à la main, sans framework.

À chaque étape, le LLM reçoit la conversation et la liste des outils. S'il
demande un outil, la boucle l'exécute, ajoute le résultat à la conversation et
recommence. S'il répond en texte, c'est la réponse finale. La boucle s'arrête
aussi après `etapes_max` étapes, en demandant une réponse sans outil.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from .llm import ReponseLLM, _arguments_en_dict
from .outils import NOMS_OUTILS, SPECIFICATIONS, BoiteAOutils
from .prompts import LIMITE_ETAPES, SYSTEME


@dataclass
class Usage:
    """Cumul des tokens et des appels au LLM sur un épisode."""

    tokens_entree: int = 0
    tokens_sortie: int = 0
    appels_llm: int = 0

    def ajouter(self, reponse: ReponseLLM) -> None:
        self.tokens_entree += reponse.tokens_entree
        self.tokens_sortie += reponse.tokens_sortie
        self.appels_llm += 1


def _objets_json(texte: str) -> list[str]:
    """Repère les objets JSON équilibrés présents dans un texte."""
    objets = []
    position = 0
    while position < len(texte):
        if texte[position] != "{":
            position += 1
            continue
        profondeur = 0
        dans_chaine = False
        echappe = False
        for fin in range(position, len(texte)):
            caractere = texte[fin]
            if dans_chaine:
                if echappe:
                    echappe = False
                elif caractere == "\\":
                    echappe = True
                elif caractere == '"':
                    dans_chaine = False
            elif caractere == '"':
                dans_chaine = True
            elif caractere == "{":
                profondeur += 1
            elif caractere == "}":
                profondeur -= 1
                if profondeur == 0:
                    objets.append(texte[position : fin + 1])
                    position = fin
                    break
        position += 1
    return objets


def extraire_appels_du_texte(contenu: str, noms: list[str]) -> list[dict]:
    """Secours : certains petits modèles écrivent l'appel d'outil en JSON dans leur réponse."""
    appels: list[dict] = []
    for brut in _objets_json(contenu or ""):
        try:
            objet = json.loads(brut)
        except json.JSONDecodeError:
            continue
        if not isinstance(objet, dict):
            continue
        nom = objet.get("name") or objet.get("nom") or objet.get("tool")
        arguments = objet.get("arguments") or objet.get("parameters") or objet.get("args") or {}
        if isinstance(objet.get("function"), dict):
            nom = objet["function"].get("name")
            arguments = objet["function"].get("arguments") or {}
        if nom in noms:
            appels.append({"id": f"texte_{len(appels)}", "nom": nom, "arguments": _arguments_en_dict(arguments)})
    return appels


def executer_agent(
    client,
    question: str,
    boite: BoiteAOutils,
    usage: Usage,
    etapes_max: int = 8,
    graine: int | None = None,
) -> tuple[str, list[dict]]:
    """Fait tourner la boucle et renvoie (réponse finale, trace des étapes)."""
    messages: list[dict] = [
        {"role": "system", "content": SYSTEME},
        {"role": "user", "content": question},
    ]
    trace: list[dict] = []
    deja_faits: set[str] = set()

    for etape in range(1, etapes_max + 1):
        reponse = client.discuter(messages, outils=SPECIFICATIONS, graine=graine)
        usage.ajouter(reponse)
        appels = reponse.appels_outils or extraire_appels_du_texte(reponse.contenu, NOMS_OUTILS)
        if not appels:
            return reponse.contenu, trace

        messages.append(
            {
                "role": "assistant",
                "content": reponse.contenu if reponse.appels_outils else "",
                "appels_outils": appels,
            }
        )
        for appel in appels:
            signature = appel["nom"] + json.dumps(appel["arguments"], sort_keys=True, ensure_ascii=False)
            if signature in deja_faits:
                resultat = "Appel déjà effectué avec les mêmes arguments : utilise le résultat précédent et réponds."
            else:
                deja_faits.add(signature)
                resultat = boite.executer(appel["nom"], appel["arguments"])
            trace.append(
                {"etape": etape, "outil": appel["nom"], "arguments": appel["arguments"], "resultat": resultat[:500]}
            )
            messages.append({"role": "tool", "id_appel": appel["id"], "nom": appel["nom"], "content": resultat})

    messages.append({"role": "user", "content": LIMITE_ETAPES})
    reponse = client.discuter(messages, outils=None, graine=graine)
    usage.ajouter(reponse)
    trace.append({"etape": etapes_max + 1, "outil": None, "arguments": {}, "resultat": "limite d'étapes atteinte"})
    return reponse.contenu, trace
