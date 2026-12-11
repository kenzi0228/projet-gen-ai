import json

from scripts.tracer_resultats import tracer


def test_tracer_figures(tmp_path):
    entree = tmp_path / "resultats.json"
    sortie = tmp_path / "figures"
    niveaux = {
        "0": {"exactitude": 0.5, "exactitude_par_type": {"documents": None}, "latence_mediane": 0.2},
        "1": {"rappel": 0.75, "fidelite": None, "tokens_entree": 80, "tokens_sortie": 20},
    }
    entree.write_text(json.dumps({"niveaux": niveaux}), encoding="utf-8")

    chemins = tracer(entree, sortie)

    assert set(chemins) == {sortie / nom for nom in (
        "exactitude_par_niveau.png", "cout_par_niveau.png", "qualite_rag.png",
    )}
    for chemin in chemins:
        assert chemin.is_file()
        assert chemin.stat().st_size > 0
