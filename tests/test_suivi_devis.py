"""Nettoyage du suivi des devis de Bruno."""

from datetime import date, datetime

import pytest

from loader.suivi_devis import (
    marquer_doublons,
    nettoyer_client,
    nettoyer_date,
    nettoyer_numero,
    nettoyer_statut,
)


@pytest.mark.parametrize("valeur, attendu", [
    (datetime(2026, 11, 28), date(2026, 11, 28)),
    ("11/10", date(2026, 10, 11)),
    ("17-10-26", date(2026, 10, 17)),
    ("17/02/2026", date(2026, 2, 17)),
    ("31/02", None),
    ("bientôt", None),
    (None, None),
])
def test_date(valeur, attendu):
    assert nettoyer_date(valeur) == attendu


@pytest.mark.parametrize("valeur, attendu", [
    ("D2026-001", "D2026-001"), ("D2", "D2026-002"), ("2026/7", "D2026-007"), ("??", None),
])
def test_numero(valeur, attendu):
    assert nettoyer_numero(valeur) == attendu


@pytest.mark.parametrize("valeur, attendu", [
    ("SIGNE", "signe"), ("signé", "signe"), ("ok", "signe"), ("relancé 2x", "relance"),
    ("à refaire", "a_refaire"), (None, "inconnu"), ("bof", "inconnu"),
])
def test_statut(valeur, attendu):
    assert nettoyer_statut(valeur) == attendu


def test_client_en_capitales():
    assert nettoyer_client("MME BERTRAND-LEMOINE") == "Mme Bertrand-Lemoine"
    assert nettoyer_client("SCI Les Tilleuls") == "SCI Les Tilleuls"


def test_doublons_marques_sans_etre_supprimes():
    lignes = [{"numero": "D2026-026"}, {"numero": "D2026-026"}, {"numero": "D2026-027"}]
    marquer_doublons(lignes)
    assert [l["est_doublon"] for l in lignes] == [False, True, False]
