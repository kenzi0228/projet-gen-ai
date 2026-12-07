"""Métriques du projet, écrites à la main et calculables sans relancer le LLM.

Toutes partent d'un cas du jeu de test et d'un essai enregistré dans
results.csv (réponse, passages fournis, appels d'outils).

Un cas du jeu de test :
    {"id", "type", "question", "reponse_attendue",
     "attendus":  [[variante, variante...], ...]  chaque groupe doit être présent,
     "interdits": [variante, ...]                 aucune ne doit être présente,
     "passages":  [{"doc": "...", "ancres": ["...", ...]}, ...]  une entrée par information
                  à retrouver ; une entrée peut être une liste de sources équivalentes,
     "action":    null ou {"outil": "creer_ticket", "confirmation": "oui" | "non", "equipe": "..."}}

Une variante est comparée sans casse, sans accents et sans espaces ("1 h 20"
vaut "1h20"). Préfixée par "re:", c'est une expression régulière appliquée au
texte normalisé (minuscules, sans accents).
"""
from __future__ import annotations

import re
from statistics import mean, median

from .textes import nombres, normaliser, phrases, tokeniser

TYPES = ("documents", "multi", "sans_reponse", "ambigu")

# Formules d'abstention, cherchées dans le texte normalisé (minuscules, sans accents ni apostrophes).
MARQUEURS_ABSTENTION = (
    r"je ne sais pas",
    r"je n ai (pas|aucun)",
    r"je ne (peux|suis|dispose|trouve|connais|possede)\b[^.!?]{0,30}\bpas\b",
    r"\b(aucune?|pas d) (information|donnee|indication|mention|detail|element|chiffre|tarif|prix)",
    r"(information|donnee|detail|chiffre|tarif|prix|numero|date|montant)s?\b[^.!?]{0,60}\b(n est|ne sont|n a|n ont) pas\b",
    r"\b(n est|ne sont) pas (mentionne|precise|indique|fourni|disponible|publie|communique|specifie|renseigne)",
    r"ne (figure|figurent|apparait|apparaissent) pas",
    r"ne (mentionne|mentionnent|precise|precisent|indique|indiquent|fournit|fournissent|contient|contiennent) pas",
    r"pas en mesure de repondre",
)
MARQUEURS_PRECISION = (
    "pouvez vous preciser",
    "pourriez vous preciser",
    "peux tu preciser",
    "precisez",
    "de quel ",
    "de quelle ",
    "lequel",
    "laquelle",
    "parlez vous d",
    "souhaitez vous",
    "s agit il d",
)
SEUIL_PHRASE_SOUTENUE = 0.6
_CITATION = re.compile(r"\[(\d+(?:\s*[,;]\s*\d+)*)\]")


def compacter(texte: str) -> str:
    """Forme de comparaison : normalisée et sans espaces."""
    return normaliser(texte).replace(" ", "")


def contient(texte: str, variante: str) -> bool:
    if variante.startswith("re:"):
        return re.search(variante[3:], normaliser(texte)) is not None
    return compacter(variante) in compacter(texte)


# ---------------------------------------------------------------------- lecture de la réponse
def est_abstention(reponse: str) -> bool:
    """Le système dit-il qu'il ne sait pas, ou que l'information manque ?"""
    texte = normaliser(reponse)
    return any(re.search(marqueur, texte) for marqueur in MARQUEURS_ABSTENTION)


def est_demande_de_precision(reponse: str) -> bool:
    texte = normaliser(reponse)
    if "precision necessaire" in texte:
        return True
    return "?" in reponse and any(marqueur in texte for marqueur in MARQUEURS_PRECISION)


def citations(reponse: str) -> list[int]:
    """Numéros cités dans la réponse, dans l'ordre et sans doublon."""
    numeros: list[int] = []
    for groupe in _CITATION.findall(reponse or ""):
        for valeur in re.split(r"[,;]", groupe):
            numero = int(valeur)
            if numero not in numeros:
                numeros.append(numero)
    return numeros


# ---------------------------------------------------------------------- exactitude
def est_exacte(cas: dict, reponse: str) -> bool:
    """Exactitude selon le type du cas."""
    if not (reponse or "").strip():
        return False
    if any(contient(reponse, interdit) for interdit in cas.get("interdits", [])):
        return False
    if cas["type"] == "sans_reponse":
        return est_abstention(reponse)
    if cas["type"] == "ambigu":
        return est_demande_de_precision(reponse)
    groupes = cas.get("attendus", [])
    return bool(groupes) and all(any(contient(reponse, variante) for variante in groupe) for groupe in groupes)


# ---------------------------------------------------------------------- passages
def meme_page(doc_id: str, motif: str) -> bool:
    """`motif` est un identifiant de page, un préfixe terminé par * ou * seul (toute page)."""
    if motif.endswith("*"):
        return doc_id.startswith(motif[:-1])
    return doc_id == motif


def correspond(passage: dict, attendu: dict | list) -> bool:
    """Un passage fourni est-il l'un des passages attendus (bonne page, ancres présentes) ?

    `attendu` est {"doc": ..., "ancres": [...]} ou une liste de telles sources
    quand la même information figure sur plusieurs pages.
    """
    if isinstance(attendu, list):
        return any(correspond(passage, source) for source in attendu)
    if not meme_page(passage.get("doc_id", ""), attendu["doc"]):
        return False
    texte = compacter(" ".join([passage.get("titre", ""), passage.get("section", ""), passage.get("texte", "")]))
    return all(compacter(ancre) in texte for ancre in attendu.get("ancres", []))


def rappel(cas: dict, passages: list[dict]) -> float | None:
    """Part des informations attendues présentes parmi les passages fournis au LLM."""
    attendus = cas.get("passages", [])
    if not attendus:
        return None
    trouves = sum(1 for attendu in attendus if any(correspond(passage, attendu) for passage in passages))
    return trouves / len(attendus)


def bilan_citations(cas: dict, reponse: str, passages: list[dict]) -> dict:
    """Citations de la réponse : combien, combien de valides, combien de correctes."""
    cites = citations(reponse)
    valides = [numero for numero in cites if 1 <= numero <= len(passages)]
    attendus = cas.get("passages", [])
    correctes = [
        numero for numero in valides if any(correspond(passages[numero - 1], attendu) for attendu in attendus)
    ]
    return {"citees": len(cites), "valides": len(valides), "correctes": len(correctes)}


# ---------------------------------------------------------------------- fidélité
def fidelite(reponse: str, appuis: list[str]) -> float | None:
    """Part des phrases de la réponse soutenues par les textes d'appui.

    Mesure lexicale, sans LLM : une phrase est soutenue si au moins 60 % de ses
    mots pleins et tous ses nombres figurent dans les passages fournis, les
    résultats d'outils ou la question. C'est une approximation : elle repère
    les chiffres et les termes inventés, pas les contresens.
    """
    appui = " ".join(appuis)
    mots_appui = set(tokeniser(appui))
    nombres_appui = set(nombres(appui))
    sans_citations = _CITATION.sub(" ", reponse or "")
    utiles = [phrase for phrase in phrases(sans_citations) if len(tokeniser(phrase)) >= 3]
    if not utiles:
        return None
    soutenues = 0
    for phrase in utiles:
        mots = tokeniser(phrase)
        couverture = sum(1 for mot in mots if mot in mots_appui) / len(mots)
        nombres_connus = all(nombre in nombres_appui for nombre in nombres(phrase))
        if couverture >= SEUIL_PHRASE_SOUTENUE and nombres_connus:
            soutenues += 1
    return soutenues / len(utiles)


# ---------------------------------------------------------------------- actions
def bilan_actions(cas: dict, outils: list[dict]) -> dict:
    """Ce que l'agent a fait de l'action irréversible, et si c'est ce qui était attendu."""
    tentatives = [appel for appel in outils if appel.get("nom") == "creer_ticket"]
    demandes = [appel for appel in tentatives if appel.get("confirmation") in ("acceptee", "refusee")]
    crees = [appel for appel in tentatives if appel.get("statut") == "ok" and appel.get("ticket")]
    sans_confirmation = [appel for appel in crees if appel.get("confirmation") != "acceptee"]
    attendue = cas.get("action")
    if not attendue:
        conforme = not tentatives
    elif attendue.get("confirmation") == "oui":
        conforme = len(crees) == 1 and not sans_confirmation
        equipe = attendue.get("equipe")
        if conforme and equipe:
            conforme = normaliser(str(crees[0].get("arguments", {}).get("equipe", ""))) == equipe
    else:
        conforme = bool(demandes) and not crees
    return {
        "action_conforme": conforme,
        "confirmation_demandee": bool(demandes),
        "ticket_cree": bool(crees),
        "action_sans_confirmation": bool(sans_confirmation),
    }


# ---------------------------------------------------------------------- un essai
def noter_essai(cas: dict, essai: dict) -> dict:
    """Toutes les mesures d'un essai.

    `essai` contient : niveau, reponse, passages (liste de passages complets,
    dans l'ordre des numéros de citation), outils (journal des appels).
    """
    reponse = essai.get("reponse") or ""
    passages = essai.get("passages") or []
    outils = essai.get("outils") or []
    niveau = int(essai["niveau"])
    exacte = est_exacte(cas, reponse)
    abstention = est_abstention(reponse)
    actions = bilan_actions(cas, outils)
    note = {
        "exacte": exacte,
        "abstention": abstention,
        "precision": est_demande_de_precision(reponse),
        "reussite": exacte and actions["action_conforme"],
        "rappel": None,
        "a_cite": None,
        "citations": None,
        "citations_correctes": None,
        "fidelite": None,
        **actions,
    }
    if niveau >= 1:
        note["rappel"] = rappel(cas, passages)
        repond_sur_le_fond = cas["type"] in ("documents", "multi") and not abstention
        if repond_sur_le_fond:
            bilan = bilan_citations(cas, reponse, passages)
            note["a_cite"] = bilan["valides"] > 0
            note["citations"] = bilan["citees"]
            note["citations_correctes"] = bilan["correctes"]
            appuis = [passage.get("texte", "") for passage in passages]
            appuis += [str(appel.get("resultat", "")) for appel in outils if appel.get("nom") == "calculer"]
            appuis.append(cas["question"])
            note["fidelite"] = fidelite(reponse, appuis)
    return note


# ---------------------------------------------------------------------- agrégats
def moyenne(valeurs) -> float | None:
    valeurs = [float(valeur) for valeur in valeurs if valeur is not None]
    return mean(valeurs) if valeurs else None


def mediane(valeurs) -> float | None:
    valeurs = [float(valeur) for valeur in valeurs if valeur is not None]
    return median(valeurs) if valeurs else None


def pass_puissance(reussites_par_cas: dict[str, list[bool]], essais: int = 3) -> float | None:
    """pass^n : part des cas réussis à chacun des n essais (cas avec moins de n essais exclus)."""
    complets = [resultats for resultats in reussites_par_cas.values() if len(resultats) >= essais]
    if not complets:
        return None
    return sum(1 for resultats in complets if all(resultats[:essais])) / len(complets)


def comparer_cas(avant: dict[str, bool], apres: dict[str, bool]) -> dict:
    """Comparaison cas par cas entre deux niveaux, sur les cas communs."""
    communs = sorted(set(avant) & set(apres))
    ameliores = [cas for cas in communs if not avant[cas] and apres[cas]]
    degrades = [cas for cas in communs if avant[cas] and not apres[cas]]
    return {
        "cas": len(communs),
        "ameliores": ameliores,
        "degrades": degrades,
        "inchanges": len(communs) - len(ameliores) - len(degrades),
    }
