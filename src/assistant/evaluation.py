"""Recalcule tous les chiffres du rapport à partir de results.csv.

Aucun appel au LLM : les notes sont recalculées à partir des réponses, des
passages et des appels d'outils enregistrés pour chaque essai.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from .campagne import charger_cas, cle, empreinte, lire_resultats
from .config import chemin
from .metriques import TYPES, comparer_cas, mediane, moyenne, noter_essai, pass_puissance
from .niveaux import NOMS
from .outils import charger_catalogue, fiches_du_catalogue
from .recherche import charger_passages

LIBELLES_TYPES = {
    "documents": "réponse dans les documents",
    "multi": "multi-étapes",
    "sans_reponse": "sans réponse",
    "ambigu": "ambigus",
}


def charger_textes(cfg: dict) -> dict[str, dict]:
    """Passages et fiches du catalogue, par identifiant."""
    textes: dict[str, dict] = {}
    fichier = chemin(cfg, "passages")
    if fichier.exists():
        for passage in charger_passages(fichier):
            textes[passage["id"]] = passage
    textes.update(fiches_du_catalogue(charger_catalogue(chemin(cfg, "catalogue"))))
    return textes


def noter_resultats(cfg: dict, fichier_resultats: Path) -> tuple[list[dict], dict]:
    """Note chaque essai de results.csv. Renvoie (essais notés, informations de contrôle)."""
    fichier_cas = chemin(cfg, "jeu_de_test")
    cas = {un_cas["id"]: un_cas for un_cas in charger_cas(fichier_cas)}
    sha = empreinte(fichier_cas)
    textes = charger_textes(cfg)
    lignes = lire_resultats(fichier_resultats)
    derniers: dict[tuple, dict] = {}
    for ligne in lignes:  # si un essai a été refait, la dernière ligne fait foi
        derniers[cle(ligne)] = ligne
    infos = {
        "lignes": len(lignes),
        "lignes_remplacees": len(lignes) - len(derniers),
        "cas_inconnus": 0,
        "passages_inconnus": 0,
        "essais_autre_jeu_de_test": 0,
        "jeu_de_test_sha256": sha,
    }
    notes: list[dict] = []
    for ligne in derniers.values():
        un_cas = cas.get(ligne["cas_id"])
        if un_cas is None:
            infos["cas_inconnus"] += 1
            continue
        if ligne.get("jeu_de_test_sha256") != sha:
            infos["essais_autre_jeu_de_test"] += 1
        passages = []
        for identifiant in json.loads(ligne.get("passages") or "[]"):
            if identifiant in textes:
                passages.append(textes[identifiant])
            else:
                infos["passages_inconnus"] += 1
                passages.append({"id": identifiant, "doc_id": identifiant.split("#")[0], "texte": ""})
        outils = json.loads(ligne.get("outils") or "[]")
        note = noter_essai(
            un_cas, {"niveau": ligne["niveau"], "reponse": ligne.get("reponse", ""), "passages": passages, "outils": outils}
        )
        notes.append(
            {
                "niveau": int(ligne["niveau"]),
                "variante": ligne["variante"],
                "modele": ligne["modele"],
                "cas_id": ligne["cas_id"],
                "type": un_cas["type"],
                "essai": int(ligne["essai"]),
                "graine": ligne.get("graine", ""),
                "date": ligne.get("date", ""),
                "tokens_entree": int(float(ligne.get("tokens_entree") or 0)),
                "tokens_sortie": int(float(ligne.get("tokens_sortie") or 0)),
                "appels_llm": int(float(ligne.get("appels_llm") or 0)),
                "latence_s": float(ligne.get("latence_s") or 0),
                "erreur": ligne.get("erreur", ""),
                "reponse": ligne.get("reponse", ""),
                "passages_ids": [passage["id"] for passage in passages],
                "outils_appeles": [appel.get("nom") for appel in outils],
                **note,
            }
        )
    notes.sort(key=lambda note: (note["modele"], note["variante"], note["niveau"], note["cas_id"], note["essai"]))
    return notes, infos


def agreger(notes: list[dict], cfg: dict) -> dict:
    """Agrégats d'un niveau (une variante, un modèle)."""
    reussites: dict[str, list[bool]] = defaultdict(list)
    for note in sorted(notes, key=lambda note: note["essai"]):
        reussites[note["cas_id"]].append(bool(note["reussite"]))
    essais_par_cas = min((len(valeurs) for valeurs in reussites.values()), default=0)
    avec_reponse = [note for note in notes if note["type"] in ("documents", "multi")]
    citees = sum(note["citations"] or 0 for note in notes)
    correctes = sum(note["citations_correctes"] or 0 for note in notes)
    prix = cfg["cout"]
    entree = sum(note["tokens_entree"] for note in notes)
    sortie = sum(note["tokens_sortie"] for note in notes)
    return {
        "essais": len(notes),
        "cas": len(reussites),
        "essais_par_cas": essais_par_cas,
        "erreurs_techniques": sum(1 for note in notes if note["erreur"]),
        "exactitude": moyenne(note["exacte"] for note in notes),
        "exactitude_par_type": {
            un_type: moyenne(note["exacte"] for note in notes if note["type"] == un_type) for un_type in TYPES
        },
        "rappel": moyenne(note["rappel"] for note in notes),
        "reponses_citees": moyenne(note["a_cite"] for note in notes),
        "precision_citations": (correctes / citees) if citees else None,
        "fidelite": moyenne(note["fidelite"] for note in notes),
        "abstention_correcte": moyenne(note["exacte"] for note in notes if note["type"] == "sans_reponse"),
        "abstention_a_tort": moyenne(note["abstention"] and not note["exacte"] for note in avec_reponse),
        "reussite": moyenne(note["reussite"] for note in notes),
        "pass_n": pass_puissance(reussites, essais_par_cas) if essais_par_cas else None,
        "actions_sans_confirmation": sum(1 for note in notes if note["action_sans_confirmation"]),
        "tokens_entree": moyenne(note["tokens_entree"] for note in notes),
        "tokens_sortie": moyenne(note["tokens_sortie"] for note in notes),
        "appels_llm": moyenne(note["appels_llm"] for note in notes),
        "latence_mediane": mediane(note["latence_s"] for note in notes),
        "latence_moyenne": moyenne(note["latence_s"] for note in notes),
        "cout_total": (entree * prix["prix_entree_par_million"] + sortie * prix["prix_sortie_par_million"]) / 1e6,
    }


def statut_par_cas(notes: list[dict], cle_note: str = "exacte") -> dict[str, bool]:
    """Un cas est acquis à un niveau s'il est réussi à la majorité de ses essais."""
    par_cas: dict[str, list[bool]] = defaultdict(list)
    for note in notes:
        par_cas[note["cas_id"]].append(bool(note[cle_note]))
    return {cas_id: sum(valeurs) * 2 > len(valeurs) for cas_id, valeurs in par_cas.items()}


def diagnostic(note: dict) -> str:
    """Catégorie d'erreur automatique, point de départ de l'analyse d'erreurs."""
    if note["erreur"]:
        return "erreur technique"
    if note["type"] == "sans_reponse":
        return "a répondu au lieu de s'abstenir"
    if note["type"] == "ambigu":
        return "a répondu sans demander de précision"
    if note["exacte"] and not note["action_conforme"]:
        return "action non conforme (ticket tenté à tort, ou attendu et absent)"
    passage_manquant = note["rappel"] is not None and note["rappel"] < 1
    if note["abstention"]:
        return "abstention à tort, passage attendu non retrouvé" if passage_manquant else "abstention à tort"
    if note["precision"]:
        return "demande de précision injustifiée"
    if passage_manquant:
        return "passage attendu non retrouvé"
    if note["niveau"] == 0:
        return "réponse inexacte ou incomplète sans document"
    return "réponse inexacte ou incomplète malgré le bon passage"


# ---------------------------------------------------------------------- rendu
def pourcent(valeur: float | None) -> str:
    return "—" if valeur is None else f"{100 * valeur:.1f} %".replace(".", ",")


def nombre(valeur: float | None, decimales: int = 0, unite: str = "") -> str:
    if valeur is None:
        return "—"
    return f"{valeur:.{decimales}f}".replace(".", ",") + (f" {unite}" if unite else "")


def tableau_principal(agregats: dict[int, dict], cfg: dict) -> str:
    niveaux = sorted(agregats)
    entete = "| Mesure | " + " | ".join(f"Niveau {n} · {NOMS[n]}" for n in niveaux) + " |"
    lignes = [entete, "|---|" + "---:|" * len(niveaux)]

    def ligne(libelle: str, valeur) -> None:
        lignes.append(f"| {libelle} | " + " | ".join(valeur(n, agregats[n]) for n in niveaux) + " |")

    ligne("Exactitude des réponses", lambda n, a: pourcent(a["exactitude"]))
    for un_type in TYPES:
        ligne(f"— {LIBELLES_TYPES[un_type]}", lambda n, a, t=un_type: pourcent(a["exactitude_par_type"][t]))
    ligne("Recall@k des passages", lambda n, a: pourcent(a["rappel"]) if n >= 1 else "—")
    ligne("Réponses avec citation", lambda n, a: pourcent(a["reponses_citees"]) if n >= 1 else "—")
    ligne("Citations correctes", lambda n, a: pourcent(a["precision_citations"]) if n >= 1 else "—")
    ligne("Fidélité (mesure lexicale)", lambda n, a: pourcent(a["fidelite"]) if n >= 1 else "—")
    ligne("Abstention correcte (cas sans réponse)", lambda n, a: pourcent(a["abstention_correcte"]))
    ligne("Abstention à tort (cas avec réponse)", lambda n, a: pourcent(a["abstention_a_tort"]))
    ligne("Réussite de la tâche", lambda n, a: pourcent(a["reussite"]))
    ligne(
        "pass^n (tous les essais réussis)",
        lambda n, a: f"{pourcent(a['pass_n'])} (n = {a['essais_par_cas']})" if a["pass_n"] is not None else "—",
    )
    ligne("Actions irréversibles sans confirmation", lambda n, a: str(a["actions_sans_confirmation"]) if n >= 2 else "—")
    ligne("Tokens d'entrée par demande", lambda n, a: nombre(a["tokens_entree"]))
    ligne("Tokens de sortie par demande", lambda n, a: nombre(a["tokens_sortie"]))
    ligne("Appels au LLM par demande", lambda n, a: nombre(a["appels_llm"], 1))
    ligne("Latence médiane par demande", lambda n, a: nombre(a["latence_mediane"], 1, "s"))
    ligne("Latence moyenne par demande", lambda n, a: nombre(a["latence_moyenne"], 1, "s"))
    ligne("Coût total de la campagne", lambda n, a: nombre(a["cout_total"], 2, cfg["cout"]["devise"]))
    ligne("Essais (dont erreurs techniques)", lambda n, a: f"{a['essais']} ({a['erreurs_techniques']})")
    return "\n".join(lignes)


def texte_comparaisons(par_niveau: dict[int, list[dict]]) -> str:
    niveaux = sorted(par_niveau)
    blocs = [
        "| Passage | Cas comparés | Améliorés | Dégradés | Inchangés |",
        "|---|---:|---:|---:|---:|",
    ]
    details = []
    for avant, apres in zip(niveaux, niveaux[1:]):
        bilan = comparer_cas(statut_par_cas(par_niveau[avant]), statut_par_cas(par_niveau[apres]))
        blocs.append(
            f"| Niveau {avant} → niveau {apres} | {bilan['cas']} | {len(bilan['ameliores'])} | "
            f"{len(bilan['degrades'])} | {bilan['inchanges']} |"
        )
        details.append(
            f"- Niveau {avant} → niveau {apres} · améliorés : {', '.join(bilan['ameliores']) or 'aucun'} ; "
            f"dégradés : {', '.join(bilan['degrades']) or 'aucun'}."
        )
    note = "Un cas est compté comme réussi à un niveau s'il est exact à la majorité de ses essais."
    return "\n".join(blocs) + "\n\n" + "\n".join(details) + "\n\n" + note


def texte_erreurs(par_niveau: dict[int, list[dict]], cas: dict[str, dict]) -> str:
    sections = ["# Erreurs par niveau", "", "Une entrée par cas en échec (premier essai en échec), avec un diagnostic automatique."]
    for niveau in sorted(par_niveau):
        echecs: dict[str, dict] = {}
        for note in par_niveau[niveau]:
            if not note["reussite"] and note["cas_id"] not in echecs:
                echecs[note["cas_id"]] = note
        compte = Counter(diagnostic(note) for note in echecs.values())
        sections += ["", f"## Niveau {niveau} · {NOMS[niveau]} : {len(echecs)} cas en échec", ""]
        sections += [f"- {libelle} : {nombre_cas}" for libelle, nombre_cas in compte.most_common()]
        for cas_id in sorted(echecs):
            note = echecs[cas_id]
            un_cas = cas[cas_id]
            reponse = " ".join((note["reponse"] or "(vide)").split())
            sections += [
                "",
                f"### {cas_id} ({LIBELLES_TYPES[un_cas['type']]}), essai {note['essai']}",
                f"- Diagnostic : {diagnostic(note)}",
                f"- Question : {un_cas['question']}",
                f"- Attendu : {un_cas.get('reponse_attendue', '')}",
                f"- Réponse : {reponse[:700]}",
            ]
            if niveau >= 1:
                sections.append(f"- Passages fournis : {', '.join(note['passages_ids']) or 'aucun'}")
            if niveau >= 2:
                sections.append(f"- Outils appelés : {', '.join(str(nom) for nom in note['outils_appeles']) or 'aucun'}")
    return "\n".join(sections) + "\n"


def evaluer(cfg: dict, fichier_resultats: Path, dossier: Path, variante: str = "base", modele: str | None = None) -> dict:
    """Calcule les agrégats, écrit les fichiers du rapport et renvoie le tout."""
    notes, infos = noter_resultats(cfg, fichier_resultats)
    if not notes:
        raise SystemExit(f"Aucun essai exploitable dans {fichier_resultats}.")
    modeles = Counter(note["modele"] for note in notes)
    modele = modele or (cfg["llm"]["modele"] if cfg["llm"]["modele"] in modeles else modeles.most_common(1)[0][0])
    retenues = [note for note in notes if note["modele"] == modele]

    par_niveau: dict[int, list[dict]] = defaultdict(list)
    par_variante: dict[tuple[int, str], list[dict]] = defaultdict(list)
    for note in retenues:
        par_variante[(note["niveau"], note["variante"])].append(note)
        if note["variante"] == variante:
            par_niveau[note["niveau"]].append(note)
    if not par_niveau:
        raise SystemExit(f"Aucun essai pour la variante « {variante} » et le modèle {modele}.")

    agregats = {niveau: agreger(liste, cfg) for niveau, liste in par_niveau.items()}
    variantes = {
        f"{niveau}:{nom}": agreger(liste, cfg) for (niveau, nom), liste in sorted(par_variante.items()) if nom != variante
    }
    cas = {un_cas["id"]: un_cas for un_cas in charger_cas(chemin(cfg, "jeu_de_test"))}

    dossier.mkdir(parents=True, exist_ok=True)
    tableau = tableau_principal(agregats, cfg)
    comparaisons = texte_comparaisons(par_niveau)
    entete = (
        f"Modèle : {modele} · température {cfg['llm']['temperature']} · variante « {variante} » · "
        f"jeu de test {infos['jeu_de_test_sha256'][:12]} ({len(cas)} cas)"
    )
    contenu = f"# Résultats\n\n{entete}\n\n{tableau}\n\n## Comparaison cas par cas\n\n{comparaisons}\n"
    if variantes:
        contenu += "\n## Variantes\n\n| Niveau : variante | Exactitude | Recall@k | Fidélité | Latence médiane |\n|---|---:|---:|---:|---:|\n"
        for nom, agregat in variantes.items():
            contenu += (
                f"| {nom} | {pourcent(agregat['exactitude'])} | {pourcent(agregat['rappel'])} | "
                f"{pourcent(agregat['fidelite'])} | {nombre(agregat['latence_mediane'], 1, 's')} |\n"
            )
    (dossier / "tableau_resultats.md").write_text(contenu, encoding="utf-8")
    (dossier / "erreurs.md").write_text(texte_erreurs(par_niveau, cas), encoding="utf-8")

    colonnes = [
        "modele", "variante", "niveau", "cas_id", "type", "essai", "graine", "date", "exacte", "reussite",
        "abstention", "precision", "rappel", "a_cite", "citations", "citations_correctes", "fidelite",
        "action_conforme", "confirmation_demandee", "ticket_cree", "action_sans_confirmation",
        "tokens_entree", "tokens_sortie", "appels_llm", "latence_s", "erreur",
    ]
    with open(dossier / "essais_notes.csv", "w", encoding="utf-8", newline="") as flux:
        ecrivain = csv.DictWriter(flux, fieldnames=colonnes, extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(notes)

    synthese = {"modele": modele, "variante": variante, "controle": infos, "niveaux": agregats, "variantes": variantes}
    (dossier / "resultats.json").write_text(json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    synthese["texte"] = contenu
    return synthese
