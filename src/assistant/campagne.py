"""Campagne d'évaluation : fait tourner les niveaux sur le jeu de test.

Chaque essai devient une ligne de results.csv, écrite dès qu'il est terminé :
une campagne interrompue reprend là où elle s'est arrêtée.
"""
from __future__ import annotations

import csv
import hashlib
import json
import tempfile
from datetime import datetime
from pathlib import Path

from .niveaux import Ressources, repondre

COLONNES = [
    "date", "niveau", "variante", "cas_id", "type", "essai", "graine", "modele", "temperature",
    "jeu_de_test_sha256", "question", "reponse", "passages", "outils",
    "tokens_entree", "tokens_sortie", "appels_llm", "latence_s", "erreur",
]


def charger_cas(fichier: Path) -> list[dict]:
    with open(fichier, encoding="utf-8") as flux:
        return [json.loads(ligne) for ligne in flux if ligne.strip()]


def empreinte(fichier: Path) -> str:
    """Empreinte SHA-256 du jeu de test, indépendante des fins de ligne (Windows ou Unix)."""
    return hashlib.sha256(fichier.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def lire_resultats(fichier: Path) -> list[dict]:
    if not fichier.exists():
        return []
    with open(fichier, encoding="utf-8", newline="") as flux:
        return list(csv.DictReader(flux))


def cle(ligne: dict) -> tuple:
    return (str(ligne["niveau"]), ligne["variante"], ligne["cas_id"], str(ligne["essai"]), ligne["modele"])


def lancer(
    ressources: Ressources,
    cas: list[dict],
    niveaux: list[int],
    fichier_resultats: Path,
    sha_jeu: str,
    variante: str = "base",
    essais: int | None = None,
    forcer: bool = False,
    journal=print,
) -> int:
    """Exécute les essais manquants. Renvoie le nombre d'essais réalisés."""
    cfg = ressources.cfg
    graines = list(cfg["evaluation"]["graines"])
    if essais:
        graines = graines[:essais] if essais <= len(graines) else graines + list(
            range(max(graines) + 1, max(graines) + 1 + essais - len(graines))
        )
    modele = cfg["llm"]["modele"]
    deja = set()
    if not forcer:
        for ligne in lire_resultats(fichier_resultats):
            if not ligne.get("erreur") and ligne.get("jeu_de_test_sha256") == sha_jeu:
                deja.add(cle(ligne))

    nouveau = not fichier_resultats.exists()
    realises = 0
    total = len(niveaux) * len(cas) * len(graines)
    position = 0
    with open(fichier_resultats, "a", encoding="utf-8", newline="") as flux:
        ecrivain = csv.DictWriter(flux, fieldnames=COLONNES)
        if nouveau:
            ecrivain.writeheader()
        for niveau in niveaux:
            for un_cas in cas:
                for numero, graine in enumerate(graines, start=1):
                    position += 1
                    ligne = {
                        "niveau": niveau,
                        "variante": variante,
                        "cas_id": un_cas["id"],
                        "essai": numero,
                        "modele": modele,
                    }
                    if cle(ligne) in deja:
                        continue
                    action = un_cas.get("action") or {}
                    accepte = action.get("confirmation") == "oui"
                    with tempfile.TemporaryDirectory() as dossier:
                        resultat = repondre(
                            niveau,
                            un_cas["question"],
                            ressources,
                            graine=graine,
                            confirmer=lambda nom, arguments, accepte=accepte: accepte,
                            chemin_tickets=Path(dossier) / "tickets.jsonl",
                        )
                    ligne.update(
                        {
                            "date": datetime.now().astimezone().isoformat(timespec="seconds"),
                            "type": un_cas["type"],
                            "graine": graine,
                            "temperature": cfg["llm"]["temperature"],
                            "jeu_de_test_sha256": sha_jeu,
                            "question": un_cas["question"],
                            "reponse": resultat.reponse,
                            "passages": json.dumps([p["id"] for p in resultat.passages], ensure_ascii=False),
                            "outils": json.dumps(resultat.outils, ensure_ascii=False),
                            "tokens_entree": resultat.tokens_entree,
                            "tokens_sortie": resultat.tokens_sortie,
                            "appels_llm": resultat.appels_llm,
                            "latence_s": round(resultat.latence_s, 2),
                            "erreur": resultat.erreur,
                        }
                    )
                    ecrivain.writerow(ligne)
                    flux.flush()
                    realises += 1
                    etat = "ERREUR " + resultat.erreur[:80] if resultat.erreur else f"{resultat.latence_s:.1f} s"
                    journal(f"[{position}/{total}] niveau {niveau} · {un_cas['id']} · essai {numero} · {etat}")
    return realises
