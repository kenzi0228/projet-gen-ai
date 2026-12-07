"""Outils de l'agent : recherche, catalogue, calculatrice, création de ticket.

`creer_ticket` est la seule action irréversible : la boîte à outils demande la
confirmation de l'utilisateur avant de l'exécuter, quoi que décide le LLM.
"""
from __future__ import annotations

import ast
import json
import operator
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .prompts import RAPPEL_CITATIONS, formater_passage
from .textes import normaliser, tokeniser

IRREVERSIBLES = {"creer_ticket"}
EQUIPES = ("commercial", "support", "formation")
CATEGORIES = ("formations", "etudes_de_cas", "services")

SPECIFICATIONS = [
    {
        "type": "function",
        "function": {
            "name": "rechercher_documents",
            "description": (
                "Recherche des passages dans la documentation publique de Moodwork (offre, formations, "
                "psychologues, confidentialité, études de cas, articles). À utiliser avant toute réponse "
                "factuelle. Renvoie des passages numérotés, à citer avec leur numéro."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "requete": {"type": "string", "description": "Mots-clés ou question courte, en français."}
                },
                "required": ["requete"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consulter_catalogue",
            "description": (
                "Liste les fiches structurées du catalogue Moodwork : formations (public, durée en minutes, "
                "format), études de cas (client, secteur, résultat) ou services additionnels. Utile pour "
                "lister, filtrer ou comparer. Renvoie des fiches numérotées, à citer avec leur numéro."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "categorie": {"type": "string", "enum": list(CATEGORIES)},
                    "filtre": {
                        "type": "string",
                        "description": "Mot-clé facultatif pour filtrer les fiches : secteur, public, nom.",
                    },
                },
                "required": ["categorie"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculer",
            "description": (
                "Évalue une expression arithmétique (+, -, *, /, parenthèses, pourcentages). "
                "À utiliser pour tout calcul, au lieu de calculer de tête. L'expression ne contient que des "
                "nombres : fais d'abord les recherches, lis leurs résultats, puis appelle cet outil à l'étape suivante."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Par exemple : 12 * (80 + 420) / 60"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "creer_ticket",
            "description": (
                "Crée un ticket de suivi pour une équipe interne. Action irréversible : l'utilisateur doit "
                "confirmer. À utiliser seulement si l'utilisateur demande explicitement de transmettre une "
                "demande ou d'ouvrir un ticket."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "equipe": {"type": "string", "enum": list(EQUIPES)},
                    "objet": {"type": "string", "description": "Titre court du ticket."},
                    "description": {"type": "string", "description": "Ce que l'équipe doit savoir et faire."},
                },
                "required": ["equipe", "objet", "description"],
            },
        },
    },
]

NOMS_OUTILS = [spec["function"]["name"] for spec in SPECIFICATIONS]


# ---------------------------------------------------------------------- calculatrice
_OPERATEURS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_FONCTIONS = {"round": round, "min": min, "max": max, "abs": abs}
EXPRESSION_REFUSEE = (
    "expression refusée : elle ne doit contenir que des nombres et des opérateurs, par exemple 10 + 15. "
    "Lis les nombres dans les résultats déjà obtenus, puis rappelle l'outil avec ces nombres"
)


def evaluer_expression(expression: str) -> float:
    """Évalue une expression arithmétique sans jamais exécuter de code arbitraire."""
    texte = expression.replace("×", "*").replace("÷", "/").replace("^", "**").replace("−", "-")
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte)  # 1 200 -> 1200
    texte = re.sub(r"(?<=\d),(?=\d)", ".", texte)  # 9,5 -> 9.5
    texte = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", texte)  # 65 % -> (65/100)
    if len(texte) > 200:
        raise ValueError("expression trop longue")
    try:
        arbre = ast.parse(texte.strip(), mode="eval")
    except SyntaxError as erreur:
        raise ValueError(EXPRESSION_REFUSEE) from erreur

    def visiter(noeud: ast.AST) -> float:
        if isinstance(noeud, ast.Expression):
            return visiter(noeud.body)
        if isinstance(noeud, ast.Constant) and isinstance(noeud.value, (int, float)) and not isinstance(noeud.value, bool):
            return noeud.value
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in _OPERATEURS:
            gauche, droite = visiter(noeud.left), visiter(noeud.right)
            if isinstance(noeud.op, ast.Pow) and abs(droite) > 10:
                raise ValueError("exposant trop grand")
            return _OPERATEURS[type(noeud.op)](gauche, droite)
        if isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, (ast.UAdd, ast.USub)):
            valeur = visiter(noeud.operand)
            return valeur if isinstance(noeud.op, ast.UAdd) else -valeur
        if (
            isinstance(noeud, ast.Call)
            and isinstance(noeud.func, ast.Name)
            and noeud.func.id in _FONCTIONS
            and not noeud.keywords
        ):
            return _FONCTIONS[noeud.func.id](*[visiter(argument) for argument in noeud.args])
        raise ValueError(EXPRESSION_REFUSEE)

    return visiter(arbre)


def formater_nombre(valeur: float) -> str:
    if isinstance(valeur, float) and valeur.is_integer():
        valeur = int(valeur)
    if isinstance(valeur, int):
        return str(valeur)
    return f"{valeur:.4f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------------- catalogue
def texte_fiche(categorie: str, fiche: dict) -> str:
    """Rendu textuel d'une fiche du catalogue, identique pour le LLM et pour l'évaluation."""
    if categorie == "formations":
        minutes = int(fiche["duree_minutes"])
        heures, reste = divmod(minutes, 60)
        duree = f"{minutes} minutes ({heures} h {reste:02d})" if reste else f"{minutes} minutes ({heures} h)"
        parties = [
            f"Formation « {fiche['nom']} »",
            f"public : {fiche['public']}",
            f"durée : {duree}",
            f"format : {fiche['format']}",
        ]
        if fiche.get("objectifs"):
            parties.append(f"objectifs : {fiche['objectifs']}")
        if fiche.get("satisfaction"):
            parties.append(f"satisfaction : {fiche['satisfaction']}")
    elif categorie == "etudes_de_cas":
        parties = [f"Étude de cas « {fiche['client']} »", f"secteur : {fiche['secteur']}"]
        if fiche.get("effectif"):
            parties.append(f"effectif : {fiche['effectif']}")
        parties.append(f"résultat : {fiche['resultat']}")
    else:
        parties = [f"Service additionnel « {fiche['nom']} »", fiche["description"]]
    return " ; ".join(parties)


def fiches_du_catalogue(catalogue: dict, url_de_base: str = "https://moodwork.com/") -> dict[str, dict]:
    """Toutes les fiches du catalogue sous forme de passages citables, indexées par identifiant."""
    fiches = {}
    for categorie in CATEGORIES:
        for fiche in catalogue.get(categorie, []):
            identifiant = f"catalogue:{categorie}:{fiche['id']}"
            fiches[identifiant] = {
                "id": identifiant,
                "doc_id": fiche["source"],
                "url": url_de_base + fiche["source"],
                "titre": "Catalogue",
                "section": categorie.replace("_", " "),
                "texte": texte_fiche(categorie, fiche),
            }
    return fiches


def charger_catalogue(fichier: Path) -> dict:
    if not fichier.exists():
        return {categorie: [] for categorie in CATEGORIES}
    return json.loads(fichier.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------- boîte à outils
class BoiteAOutils:
    """Exécute les outils d'un épisode et tient le registre des passages cités.

    Les passages et les fiches reçoivent un numéro unique dans l'épisode : le
    numéro [n] cité dans la réponse renvoie à `registre[n - 1]`.
    """

    def __init__(
        self,
        rechercher: Callable[[str], list[dict]],
        catalogue: dict,
        chemin_tickets: Path,
        confirmer: Callable[[str, dict], bool],
    ) -> None:
        self.rechercher = rechercher
        self.catalogue = catalogue
        self.fiches = fiches_du_catalogue(catalogue)
        self.chemin_tickets = Path(chemin_tickets)
        self.confirmer = confirmer
        self.registre: list[dict] = []
        self.journal: list[dict] = []

    def numero(self, passage: dict) -> int:
        for position, connu in enumerate(self.registre, start=1):
            if connu["id"] == passage["id"]:
                return position
        self.registre.append(passage)
        return len(self.registre)

    def executer(self, nom: str, arguments: dict) -> str:
        """Exécute un outil et renvoie son résultat sous forme de texte pour le LLM."""
        entree = {"nom": nom, "arguments": arguments, "statut": "ok", "confirmation": None}
        self.journal.append(entree)
        try:
            if nom == "rechercher_documents":
                resultat = self._rechercher(arguments)
            elif nom == "consulter_catalogue":
                resultat = self._catalogue(arguments)
            elif nom == "calculer":
                resultat = self._calculer(arguments)
            elif nom == "creer_ticket":
                resultat = self._ticket(arguments, entree)
            else:
                entree["statut"] = "inconnu"
                resultat = f"Outil inconnu : {nom}. Outils disponibles : {', '.join(NOMS_OUTILS)}."
        except (KeyError, TypeError, ValueError, SyntaxError, ZeroDivisionError, OverflowError) as erreur:
            entree["statut"] = "erreur"
            resultat = f"Erreur de l'outil {nom} : {erreur}. Corrige les arguments et réessaie."
        entree["resultat"] = resultat[:300]
        return resultat

    def _rechercher(self, arguments: dict) -> str:
        requete = str(arguments["requete"]).strip()
        if not requete:
            raise ValueError("requête vide")
        passages = self.rechercher(requete)
        if not passages:
            return "Aucun passage pertinent n'a été trouvé pour cette requête."
        texte = "\n\n".join(formater_passage(self.numero(passage), passage) for passage in passages)
        return f"{texte}\n\n{RAPPEL_CITATIONS}"

    def _catalogue(self, arguments: dict) -> str:
        categorie = str(arguments["categorie"]).strip()
        if categorie not in CATEGORIES:
            raise ValueError(f"catégorie inconnue, choisir parmi {', '.join(CATEGORIES)}")
        prefixe = f"catalogue:{categorie}:"
        fiches = [fiche for identifiant, fiche in self.fiches.items() if identifiant.startswith(prefixe)]
        mots = tokeniser(str(arguments.get("filtre") or ""))
        if mots:
            retenues = [f for f in fiches if all(mot in tokeniser(f["texte"]) for mot in mots)]
            if not retenues:
                noms = " ; ".join(fiche["texte"].split(" ; ")[0] for fiche in fiches)
                return f"Aucune fiche ne correspond au filtre « {arguments['filtre']} ». Fiches existantes : {noms}."
            fiches = retenues
        if not fiches:
            return "Le catalogue ne contient aucune fiche dans cette catégorie."
        lignes = [f"[{self.numero(fiche)}] {fiche['texte']} (source : {fiche['url']})" for fiche in fiches]
        return f"{len(fiches)} fiche(s) :\n" + "\n".join(lignes) + f"\n\n{RAPPEL_CITATIONS}"

    def _calculer(self, arguments: dict) -> str:
        expression = str(arguments["expression"])
        return f"{expression} = {formater_nombre(evaluer_expression(expression))}"

    def _ticket(self, arguments: dict, entree: dict) -> str:
        equipe = normaliser(str(arguments["equipe"]))
        objet = str(arguments["objet"]).strip()
        description = str(arguments["description"]).strip()
        if equipe not in EQUIPES:
            raise ValueError(f"équipe inconnue, choisir parmi {', '.join(EQUIPES)}")
        if not objet or not description:
            raise ValueError("objet et description obligatoires")
        propres = {"equipe": equipe, "objet": objet, "description": description}
        if not self.confirmer("creer_ticket", propres):
            entree["statut"] = "refuse"
            entree["confirmation"] = "refusee"
            return "Action annulée : l'utilisateur n'a pas confirmé la création du ticket."
        entree["confirmation"] = "acceptee"
        self.chemin_tickets.parent.mkdir(parents=True, exist_ok=True)
        existants = 0
        if self.chemin_tickets.exists():
            existants = sum(1 for ligne in self.chemin_tickets.read_text(encoding="utf-8").splitlines() if ligne.strip())
        ticket = {
            "id": f"TCK-{existants + 1:04d}",
            "cree_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **propres,
        }
        with open(self.chemin_tickets, "a", encoding="utf-8") as flux:
            flux.write(json.dumps(ticket, ensure_ascii=False) + "\n")
        entree["ticket"] = ticket["id"]
        return f"Ticket {ticket['id']} créé pour l'équipe {equipe} : {objet}."
