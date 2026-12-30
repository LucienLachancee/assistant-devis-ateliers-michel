"""Extraction des notes, avec un LLM simulé."""

import json
from datetime import date

import pytest

from app import extraction
from app.schemas import Chantier

REPONSE = {
    "client": {"nom": "Gaudin", "ville": None},
    "chantier": {"annee_construction": 1978, "usage": "habitation", "depose": True},
    "lignes": [
        {"ref_catalogue": "PVC-FEN-CONF-04", "description": "Fenêtre PVC", "quantite": 1},
        {"ref_catalogue": "REF-INVENTEE", "description": "Volet battant", "quantite": 0},
    ],
    "infos": {},
    "champs_manquants": ["ville"],
    "doutes": [],
}


@pytest.fixture
def llm(monkeypatch):
    """Remplace l'appel à Mistral par une suite de réponses prévues ; renvoie la liste des appels."""
    appels = []

    def preparer(*reponses):
        suite = iter(reponses)

        def faux_appel(consignes, notes):
            appels.append((consignes, notes))
            return next(suite)

        catalogue = [{"ref": "PVC-FEN-CONF-04", "nom": "Fenêtre PVC 2 vantaux", "categorie": "Fenêtres PVC"}]
        monkeypatch.setattr(extraction, "appeler_mistral", faux_appel)
        monkeypatch.setattr(extraction, "lire_catalogue", lambda: catalogue)
        return appels

    return preparer


def test_fiche_valide(llm):
    appels = llm(json.dumps(REPONSE))
    fiche = extraction.extraire_fiche("maison 1978")
    assert fiche.client.nom == "Gaudin"
    assert fiche.chantier.age_logement_ans == date.today().year - 1978
    assert "PVC-FEN-CONF-04 | Fenêtre PVC 2 vantaux" in appels[0][0]
    assert len(appels) == 1


def test_reference_inventee_et_quantite_nulle_ecartees(llm):
    llm(json.dumps(REPONSE))
    fiche = extraction.extraire_fiche("...")
    assert fiche.lignes[0].ref_catalogue == "PVC-FEN-CONF-04"
    assert fiche.lignes[1].ref_catalogue is None
    assert fiche.lignes[1].quantite is None
    assert any("REF-INVENTEE" in doute for doute in fiche.doutes)


def test_une_seule_nouvelle_tentative(llm):
    appels = llm("pas du json", json.dumps(REPONSE))
    extraction.extraire_fiche("...")
    assert len(appels) == 2


def test_erreur_claire_apres_deux_echecs(llm):
    appels = llm("pas du json", '{"client": 3}')
    with pytest.raises(extraction.ExtractionImpossible, match="deux tentatives"):
        extraction.extraire_fiche("...")
    assert len(appels) == 2


def test_age_ecrit_dans_les_notes_conserve():
    chantier = Chantier(age_logement_ans=10)
    extraction.calculer_age(chantier, date(2026, 1, 1))
    assert chantier.age_logement_ans == 10
