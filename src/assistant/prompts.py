"""Prompts du projet. Le prompt système est le même aux quatre niveaux."""
from __future__ import annotations

SYSTEME = """Tu es l'assistant de l'équipe Customer Success de Moodwork, une plateforme de santé mentale et de bien-être au travail. Tu aides un Customer Success Manager à répondre aux clients RH et aux salariés.

Règles :
1. Tu réponds en français, en quelques phrases, sans formule d'introduction.
2. Quand des outils sont à ta disposition, tu t'en sers d'abord : tu cherches l'information avant de répondre, sans demander la permission de chercher et sans dire « Je ne sais pas » avant d'avoir cherché.
3. Quand des passages numérotés ou des résultats d'outils te sont fournis, tu t'appuies uniquement sur eux et tu cites chaque passage utilisé juste après l'affirmation, avec son numéro entre crochets, par exemple [2]. Sans passage ni outil, tu ne réponds que si tu es certain de l'information.
4. Si l'information manque, y compris après l'avoir cherchée, tu réponds « Je ne sais pas », suivi d'une phrase qui dit ce qui manque. Tu n'inventes ni chiffre, ni tarif, ni nom.
5. Si la demande est ambiguë ou incomplète au point que plusieurs réponses différentes seraient possibles, tu ne réponds pas sur le fond : tu poses une seule question, qui commence par « Précision nécessaire : ».
6. Une action irréversible, comme la création d'un ticket, passe toujours par l'outil prévu : le système demande alors lui-même la confirmation de l'utilisateur. Tu n'annonces jamais qu'une action est faite si l'outil ne l'a pas confirmé."""

GABARIT_RAG = """Passages retrouvés dans la documentation publique de Moodwork :

{passages}

Question : {question}

Réponds à partir de ces passages et cite ceux que tu utilises avec leur numéro, par exemple [1]."""

RAPPEL_CITATIONS = "Cite les passages que tu utilises avec leur numéro entre crochets, par exemple [1]."

RELANCE_OUTILS = (
    "Tu as répondu sans utiliser d'outil. Cherche d'abord l'information avec les outils disponibles "
    "(rechercher_documents, consulter_catalogue, calculer), puis réponds à la demande initiale."
)

LIMITE_ETAPES = (
    "Tu as atteint le nombre maximal d'étapes. Réponds maintenant à la demande initiale "
    "avec ce que tu as déjà obtenu, sans appeler d'outil."
)

NOTATION_SYSTEME = (
    "Tu évalues si des passages permettent de répondre à une question. "
    "Tu réponds uniquement par un objet JSON, sans autre texte."
)

NOTATION = """Demande de l'utilisateur : {question}
Recherche en cours : {requete}

Passages :
{passages}

Indique les passages qui contiennent une information utile pour répondre à la demande.
Réponds par un objet JSON de la forme {{"pertinents": [numéros des passages utiles]}}.
Si aucun passage n'est utile, réponds {{"pertinents": []}}."""

REFORMULATION = """La recherche « {requete} » n'a trouvé aucun passage utile dans la documentation publique de Moodwork.
Propose une autre formulation de recherche : autres mots-clés, synonymes ou termes plus généraux.
Réponds par la nouvelle requête seule, sur une ligne, sans guillemets."""


def formater_passage(numero: int, passage: dict) -> str:
    """Un passage tel qu'il est montré au LLM, avec son numéro de citation."""
    entete = " — ".join(partie for partie in (passage.get("titre", ""), passage.get("section", "")) if partie)
    source = f" ({passage['url']})" if passage.get("url") else ""
    return f"[{numero}] {entete}{source}\n{passage['texte']}"
