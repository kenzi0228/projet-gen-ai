"""Collecte des pages publiques et extraction de leur texte.

La collecte part du sitemap, respecte robots.txt, marque une pause entre deux
pages et ne garde que le texte lisible (titres et paragraphes).
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib import robotparser
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

BALISES_IGNOREES = {
    "script", "style", "noscript", "svg", "nav", "footer", "header", "form",
    "iframe", "button", "aside", "template", "select", "picture", "video", "audio",
}
BALISES_BLOC = {
    "p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "div", "section", "article", "main",
    "td", "th", "dt", "dd", "blockquote", "figcaption", "summary", "details", "caption",
    "ul", "ol", "table", "tr", "body",
}
BALISES_TITRE = {"h1", "h2", "h3", "h4", "h5", "h6"}
PART_REPETEE = 0.5  # une ligne présente sur plus de la moitié des pages est de l'habillage


def identifiant(url: str) -> str:
    """Identifiant d'une page : son chemin, ou "accueil" pour la racine."""
    chemin_url = urlparse(url).path.strip("/")
    return chemin_url or "accueil"


def extraire_texte(html: str | bytes) -> tuple[str, str]:
    """Renvoie (titre, texte) ; les titres de section sont préfixés par "# ".

    `html` peut être donné en octets : l'encodage est alors lu dans la page elle-même.
    """
    soupe = BeautifulSoup(html, "html.parser")
    titre = ""
    h1 = soupe.find("h1")
    if h1 is not None:
        titre = h1.get_text(" ", strip=True)
    elif soupe.title is not None and soupe.title.string:
        titre = soupe.title.string.strip()
    for balise in soupe.find_all(list(BALISES_IGNOREES)):
        balise.decompose()
    racine = soupe.find("main") or soupe.find("article") or soupe.body or soupe

    lignes: list[tuple[bool, str]] = []
    bloc_courant: Tag | None = None
    morceaux: list[str] = []

    def bloc_parent(noeud) -> Tag | None:
        parent = noeud.parent
        while parent is not None and parent.name not in BALISES_BLOC:
            parent = parent.parent
        return parent

    def fermer() -> None:
        nonlocal morceaux
        texte = re.sub(r"\s+", " ", " ".join(morceaux)).strip()
        if texte and bloc_courant is not None:
            lignes.append((bloc_courant.name in BALISES_TITRE, texte))
        morceaux = []

    for noeud in racine.descendants:
        if not isinstance(noeud, NavigableString) or type(noeud) is not NavigableString:
            continue
        contenu = str(noeud).strip()
        if not contenu:
            continue
        parent = bloc_parent(noeud)
        if parent is not bloc_courant:
            fermer()
            bloc_courant = parent
        morceaux.append(contenu)
    fermer()

    # Les lignes très courtes (chiffres clés, étiquettes) sont rattachées à la suivante.
    fusionnees: list[str] = []
    attente = ""
    for est_titre, texte in lignes:
        if est_titre:
            if attente:
                fusionnees.append(attente)
                attente = ""
            fusionnees.append("# " + texte)
        elif len(texte.split()) <= 3:
            attente = f"{attente} {texte}".strip()
        else:
            fusionnees.append(f"{attente} {texte}".strip())
            attente = ""
    if attente:
        fusionnees.append(attente)

    sans_doublons: list[str] = []
    for ligne in fusionnees:
        if not sans_doublons or sans_doublons[-1] != ligne:
            sans_doublons.append(ligne)
    return titre, "\n".join(sans_doublons)


def urls_du_sitemap(xml: str, hote: str, exclure: list[str]) -> list[str]:
    """URL du sitemap sur le même hôte, hors chemins exclus, sans doublon."""
    retenues: dict[str, None] = {}
    for url in re.findall(r"<loc>\s*(.*?)\s*</loc>", xml):
        analyse = urlparse(url.strip())
        if analyse.netloc != hote:
            continue
        chemin_url = "/" + analyse.path.strip("/")
        if any(chemin_url == prefixe or chemin_url.startswith(prefixe.rstrip("/") + "/") for prefixe in exclure):
            continue
        retenues[f"{analyse.scheme}://{analyse.netloc}{chemin_url if chemin_url != '/' else '/'}"] = None
    return list(retenues)


def retirer_habillage(pages: list[dict]) -> list[dict]:
    """Retire les lignes répétées sur la plupart des pages, sauf sur la page d'accueil."""
    if len(pages) < 5:
        return pages
    presence: Counter[str] = Counter()
    for page in pages:
        presence.update(set(ligne for ligne in page["texte"].splitlines() if not ligne.startswith("# ")))
    seuil = PART_REPETEE * len(pages)
    repetees = {ligne for ligne, nombre in presence.items() if nombre > seuil}
    for page in pages:
        if page["doc_id"] == "accueil":
            continue
        page["texte"] = "\n".join(ligne for ligne in page["texte"].splitlines() if ligne not in repetees)
    return pages


def collecter(cfg: dict, destination: Path, manifeste: Path, limite: int | None = None) -> dict:
    """Télécharge les pages du sitemap et écrit pages.jsonl et son manifeste."""
    reglages = cfg["collecte"]
    sitemap = reglages["sitemap"]
    hote = urlparse(sitemap).netloc
    session = requests.Session()
    session.headers["User-Agent"] = reglages["agent_utilisateur"]

    robots = robotparser.RobotFileParser()
    reponse_robots = session.get(urljoin(sitemap, "/robots.txt"), timeout=30)
    robots.parse(reponse_robots.text.splitlines() if reponse_robots.ok else [])

    reponse = session.get(sitemap, timeout=30)
    reponse.raise_for_status()
    urls = urls_du_sitemap(reponse.text, hote, reglages["exclure"])
    urls = [url for url in urls if robots.can_fetch(reglages["agent_utilisateur"], url)]
    if limite:
        urls = urls[:limite]

    pages: list[dict] = []
    echecs: list[dict] = []
    for numero, url in enumerate(urls, start=1):
        try:
            http = session.get(url, timeout=30)
            http.raise_for_status()
            titre, texte = extraire_texte(http.content)
        except requests.RequestException as erreur:
            echecs.append({"url": url, "erreur": str(erreur)})
            continue
        finally:
            time.sleep(float(reglages["pause_s"]))
        pages.append({"doc_id": identifiant(url), "url": url, "titre": titre, "texte": texte})
        print(f"[{numero}/{len(urls)}] {url} ({len(texte.split())} mots)")

    pages = retirer_habillage(pages)
    ecartees = [page["url"] for page in pages if len(page["texte"].split()) < 30]
    pages = [page for page in pages if len(page["texte"].split()) >= 30]
    pages.sort(key=lambda page: page["doc_id"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, "w", encoding="utf-8") as flux:
        for page in pages:
            flux.write(json.dumps(page, ensure_ascii=False) + "\n")

    resume = {
        "source": sitemap,
        "collecte_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pages": len(pages),
        "mots": sum(len(page["texte"].split()) for page in pages),
        "echecs": echecs,
        "pages_ecartees_car_trop_courtes": ecartees,
        "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "licence": "Contenus © Moodwalk, tous droits réservés. Reproduction soumise à autorisation écrite (CGU, article 3). Usage pédagogique uniquement.",
    }
    manifeste.write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
    return resume


def charger_pages(chemin_pages: Path) -> list[dict]:
    with open(chemin_pages, encoding="utf-8") as flux:
        return [json.loads(ligne) for ligne in flux if ligne.strip()]
