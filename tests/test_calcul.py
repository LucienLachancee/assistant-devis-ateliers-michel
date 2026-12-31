"""Calcul du prix, sans base de données."""

from decimal import Decimal

from app.calcul import calculer_totaux
from app.schemas import Devis, LigneDevis


def ligne(**valeurs) -> LigneDevis:
    defaut = {"description": "Fenêtre", "quantite": 4, "prix_unitaire_ht": "435",
              "temps_pose": "2", "taux_horaire": "55", "taux_tva": "5.5"}
    return LigneDevis(**{**defaut, **valeurs})


def majoration(pct: str) -> dict:
    return {"code": pct, "libelle": "", "pct": pct, "mention": ""}


def test_ligne_simple():
    totaux = calculer_totaux(Devis(lignes=[ligne()], majorations=[]))
    assert totaux.lignes[0].fourniture_ht == Decimal("1740.00")
    assert totaux.lignes[0].pose_ht == Decimal("440.00")
    assert totaux.total_ht == Decimal("2180.00")
    assert totaux.total_tva == Decimal("119.90")
    assert totaux.total_ttc == Decimal("2299.90")
    assert totaux.complet


def test_majorations_additionnees_sur_la_pose_seule():
    totaux = calculer_totaux(Devis(lignes=[ligne()], majorations=[majoration("25"), majoration("15")]))
    assert totaux.majoration_pct == 40
    assert totaux.lignes[0].pose_ht == Decimal("616.00")
    assert totaux.lignes[0].fourniture_ht == Decimal("1740.00")


def test_tva_ventilee_par_taux():
    lignes = [ligne(), ligne(taux_tva="20"), ligne(taux_tva="20")]
    totaux = calculer_totaux(Devis(lignes=lignes, majorations=[]))
    assert [(t.taux, t.base_ht, t.montant) for t in totaux.tva] == [
        (Decimal("5.5"), Decimal("2180.00"), Decimal("119.90")),
        (Decimal("20"), Decimal("4360.00"), Decimal("872.00")),
    ]


def test_ligne_incomplete_bloque_la_validation():
    for manque in ({"prix_unitaire_ht": None}, {"taux_tva": None}, {"quantite": None}, {"quantite": 0}):
        totaux = calculer_totaux(Devis(lignes=[ligne(), ligne(**manque)], majorations=[]))
        assert totaux.lignes[1] is None
        assert not totaux.complet
        assert totaux.total_ht == Decimal("2180.00")


def test_devis_sans_ligne_incomplet():
    assert not calculer_totaux(Devis(lignes=[], majorations=[])).complet


def test_arrondi_au_centime_superieur():
    totaux = calculer_totaux(Devis(
        lignes=[ligne(quantite=1, prix_unitaire_ht="10.10", temps_pose=0, taux_tva="5.5")], majorations=[]
    ))
    assert totaux.total_tva == Decimal("0.56")  # 0,5555
