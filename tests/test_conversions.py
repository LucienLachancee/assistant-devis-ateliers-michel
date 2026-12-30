"""Conversion des valeurs françaises du référentiel."""

import pytest

from loader.conversions import nombre, seuil


@pytest.mark.parametrize("texte, attendu", [
    ("609,00 €", 609.0),
    ("1 470,00 €", 1470.0),
    ("1\u202f470,00\u00a0€", 1470.0),
    ("2,5 h", 2.5),
    ("5,5%", 5.5),
    (0.22, 0.22),
    (None, None),
    ("", None),
])
def test_nombre(texte, attendu):
    assert nombre(texte) == attendu


@pytest.mark.parametrize("texte, attendu", [
    ("<= 1.30 W/m²K", ("<=", 1.30)),
    ("Ud <= 1.40 W/m²K", ("<=", 1.40)),
    ("Delta R > 0.22 m²K/W", (">", 0.22)),
    ("Non requis", (None, None)),
])
def test_seuil(texte, attendu):
    assert seuil(texte) == attendu
