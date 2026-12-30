"""Règles du graphe : cas attendus par le cahier des charges."""

from datetime import date
from decimal import Decimal

import pytest

from app.regles import chercher_majorations, chercher_regles, mesures, preparer_devis
from app.schemas import Chantier, Fiche

JOUR = date(2026, 10, 14)
pytestmark = pytest.mark.usefixtures("graphe")


@pytest.mark.parametrize("ref, age, usage, code, taux", [
    ("PVC-FEN-CONF-04", 48, "habitation", "RGE-FEN-01", 5.5),
    ("PVC-FEN-CONF-04", 1, "habitation", "TVA-NEUF-AGENC-06", 20),
    ("PVC-FEN-CONF-04", 2, "habitation", "TVA-NEUF-AGENC-06", 20),
    ("PVC-FEN-CONF-04", 48, "professionnel", "TVA-NEUF-AGENC-06", 20),
    ("PVC-FEN-CONF-04", None, "habitation", "TVA-NEUF-AGENC-06", 20),
    ("PVC-FEN-CONF-04", 48, None, "TVA-NEUF-AGENC-06", 20),
    ("KL-FEN-ALU-01", 48, "habitation", "RGE-FEN-01", 5.5),
    ("KL-BAIE-ALU-02", 48, "habitation", "RGE-BAIE-02", 5.5),
    ("KL-PORTE-ALU-03", 48, "habitation", "RGE-PORTE-03", 5.5),
    ("VR-ELEC-SOMFY-09", 48, "habitation", "RGE-VOLET-04", 5.5),
    ("VR-SOLAIRE-BUB-08", 48, "habitation", "TVA-RENO-STD-05", 10),
    ("AGENC-DRESSING-10", 48, "habitation", "TVA-NEUF-AGENC-06", 20),
])
def test_regle_de_tva(ref, age, usage, code, taux):
    regle = chercher_regles(ref, age, usage, JOUR)["regle"]
    assert (regle["code"], regle["taux"]) == (code, taux)


def test_electricien_seulement_pour_le_volet_sur_secteur():
    assert chercher_regles("VR-ELEC-SOMFY-09", 48, "habitation", JOUR)["contraintes"]
    assert not chercher_regles("VR-SOLAIRE-BUB-08", 48, "habitation", JOUR)["contraintes"]


@pytest.mark.parametrize("ref, jour, etat", [
    ("BOIS-FEN-MELEZE-13", JOUR, "expire"),
    ("KL-FEN-ALU-01", JOUR, "actif"),
    ("KL-FEN-ALU-01", date(2026, 12, 10), "expire_bientot"),
    ("KL-FEN-ALU-01", date(2027, 1, 1), "expire"),
    ("BOIS-FEN-CHENE-06", JOUR, "aucun"),
])
def test_etat_de_l_accord(ref, jour, etat):
    assert chercher_regles(ref, 48, "habitation", jour)["etat_accord"] == etat


def test_reference_inconnue():
    assert chercher_regles("INCONNUE", 48, "habitation", JOUR) is None


@pytest.mark.parametrize("chantier, total", [
    ({"depose": True, "etage": 3, "ascenseur": False}, 40),
    ({"etage": 3, "ascenseur": True}, 0),
    ({"etage": 1, "ascenseur": False}, 0),
    ({"acces_difficile": True}, 15),
    ({"hyper_centre": True}, 10),
    ({}, 0),
])
def test_majorations(chantier, total):
    assert sum(m.pct for m in chercher_majorations(Chantier(**chantier))) == total


def test_mesures():
    assert mesures("125 x 115 cm") == mesures("115x125 env.") == [115, 125]
    assert mesures("2,40 m") == [240]
    assert mesures(None) == []


def fiche(chantier: dict, *lignes: dict) -> Fiche:
    return Fiche(client={}, chantier=chantier, lignes=lignes, infos={}, champs_manquants=[], doutes=[])


def test_devis_complet_avec_ligne_hors_catalogue():
    devis = preparer_devis(fiche(
        {"annee_construction": 1978, "usage": "habitation"},
        {"ref_catalogue": "PVC-FEN-CONF-04", "description": "x", "quantite": 1, "dimensions": "115x125"},
        {"description": "Volet battant bois", "quantite": 2},
    ), JOUR)
    fenetre, volet = devis.lignes
    assert (fenetre.prix_unitaire_ht, fenetre.taux_tva) == (Decimal("435.0"), "5.5")
    assert "Uw 1,15 ≤ 1,30" in fenetre.regle_raison
    assert any("Prix à vérifier" in a for a in fenetre.alertes)
    assert (volet.prix_unitaire_ht, volet.taux_tva) == (None, None)
    assert any("Hors catalogue" in a for a in volet.alertes)


def test_chantier_mixte_tva_par_ligne():
    devis = preparer_devis(fiche(
        {"age_logement_ans": 30, "usage": "mixte"},
        {"ref_catalogue": "KL-FEN-ALU-01", "description": "x", "quantite": 12, "usage": "habitation"},
        {"ref_catalogue": "KL-FEN-ALU-01", "description": "x", "quantite": 1, "usage": "professionnel"},
        {"ref_catalogue": "KL-FEN-ALU-01", "description": "x", "quantite": 1},
    ), JOUR)
    assert [l.taux_tva for l in devis.lignes] == ["5.5", "20", "20"]
    assert any("Usage" in a for a in devis.alertes)
