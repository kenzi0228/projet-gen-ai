"""Tests des composants écrits sans framework : textes, BM25, RRF, découpage, extraction."""
from __future__ import annotations

import math

from assistant.bm25 import BM25
from assistant.corpus import extraire_texte, identifiant, retirer_habillage, urls_du_sitemap
from assistant.decoupage import decouper
from assistant.fusion import fusion_rrf
from assistant.textes import nombres, normaliser, phrases, tokeniser


def test_normaliser_retire_accents_et_apostrophes():
    assert normaliser("L’Épuisement  professionnel") == "l epuisement professionnel"
    assert normaliser("cœur léger") == "coeur leger"


def test_tokeniser_retire_mots_vides_et_pluriels():
    assert tokeniser("Les formations des managers") == ["formation", "manager"]
    assert tokeniser("48 h") == ["48"]


def test_nombres_et_phrases():
    assert nombres("1 200 salariés, 9,5/10 et 65 %") == ["1200", "9.5", "10", "65"]
    assert phrases("Oui. Non !\nPeut-être") == ["Oui.", "Non !", "Peut-être"]


def test_bm25_classe_le_passage_pertinent_en_premier():
    corpus = [tokeniser(t) for t in ["la formation dure trois heures", "les cookies sont conservés trente jours", "formation formation en ligne"]]
    bm25 = BM25().indexer(corpus)
    resultats = bm25.rechercher(tokeniser("cookies conservés"), k=2)
    assert resultats[0][0] == 1
    assert all(score > 0 for _, score in resultats)
    assert bm25.rechercher(tokeniser("mot inconnu absent"), k=3) == []


def test_bm25_formule_sur_un_cas_calcule_a_la_main():
    bm25 = BM25(k1=1.5, b=0.75).indexer([["chat", "noir"], ["chien"]])
    idf = math.log((2 - 1 + 0.5) / (1 + 0.5) + 1)
    longueur_relative = 2 / 1.5
    attendu = idf * 1 * 2.5 / (1 + 1.5 * (1 - 0.75 + 0.75 * longueur_relative))
    assert math.isclose(bm25.scores(["chat"])[0], attendu)


def test_rrf_favorise_les_passages_presents_dans_les_deux_classements():
    fusion = fusion_rrf([["a", "b", "c"], ["c", "a", "d"]], k0=60)
    assert [identifiant_ for identifiant_, _ in fusion][:2] == ["a", "c"]
    assert math.isclose(dict(fusion)["a"], 1 / 61 + 1 / 62)


def test_decoupage_respecte_la_taille_et_reste_deterministe():
    page = {"doc_id": "p", "url": "u", "titre": "T", "texte": "# S1\n" + " ".join(f"mot{i}." for i in range(300)) + "\n# S2\nfin de page"}
    premiers = decouper(page, mots_max=50, recouvrement=10)
    assert premiers == decouper(page, mots_max=50, recouvrement=10)
    assert all(len(p["texte"].split()) <= 50 + 11 for p in premiers)
    assert [p["id"] for p in premiers] == [f"p#{i:02d}" for i in range(len(premiers))]
    assert premiers[-1]["section"] == "S2" or "fin de page" in premiers[-1]["texte"]


def test_extraction_garde_le_texte_et_ignore_la_navigation():
    html = """<html><head><title>Titre page</title><style>p{}</style></head><body>
    <nav><a>Menu</a></nav><main><h1>Nos formations</h1><div><span>65 %</span><span>d'adoption</span></div>
    <p>Un paragraphe <b>utile</b> pour le lecteur attentif.</p><ul><li>Premier point de la liste complète</li></ul>
    <script>var x = 1;</script></main><footer>Pied de page</footer></body></html>"""
    titre, texte = extraire_texte(html)
    assert titre == "Nos formations"
    assert "# Nos formations" in texte
    assert "65 % d'adoption Un paragraphe utile pour le lecteur attentif." in texte
    assert "Menu" not in texte and "Pied de page" not in texte and "var x" not in texte
    octets = '<html><head><meta charset="utf-8"></head><body><h1>Santé</h1><p>Les données sont hébergées en France métropolitaine.</p></body></html>'.encode("utf-8")
    assert extraire_texte(octets) == ("Santé", "# Santé\nLes données sont hébergées en France métropolitaine.")


def test_sitemap_exclut_les_pages_anglaises_et_le_contact():
    xml = """<urlset><url><loc>https://exemple.test/</loc></url><url><loc>https://exemple.test/en</loc></url>
    <url><loc>https://exemple.test/en/solutions</loc></url><url><loc>https://exemple.test/entreprises</loc></url>
    <url><loc>https://exemple.test/a-propos/contact</loc></url><url><loc>https://autre.test/x</loc></url></urlset>"""
    urls = urls_du_sitemap(xml, "exemple.test", ["/en", "/a-propos/contact"])
    assert urls == ["https://exemple.test/", "https://exemple.test/entreprises"]
    assert identifiant("https://exemple.test/") == "accueil"
    assert identifiant("https://exemple.test/solutions/formations/") == "solutions/formations"


def test_habillage_retire_les_lignes_repetees_sauf_a_l_accueil():
    pages = [{"doc_id": f"p{i}", "texte": f"Bandeau commun\nContenu propre {i}"} for i in range(5)]
    pages.append({"doc_id": "accueil", "texte": "Bandeau commun\nBienvenue"})
    nettoyees = {page["doc_id"]: page["texte"] for page in retirer_habillage(pages)}
    assert nettoyees["p0"] == "Contenu propre 0"
    assert "Bandeau commun" in nettoyees["accueil"]


def test_recherche_hybride_bm25_et_dense(moteur):
    for mode in ("bm25", "dense", "hybride"):
        resultats = moteur.chercher("combien de temps les cookies sont conservés", k=2, mode=mode)
        assert resultats, mode
        assert resultats[0]["doc_id"] == "legal/cookies", mode
    hybride = moteur.chercher("rendez-vous conseiller délai", k=1)
    assert hybride[0]["doc_id"] == "offre/accompagnement"
    assert hybride[0]["rang_bm25"] == 1
