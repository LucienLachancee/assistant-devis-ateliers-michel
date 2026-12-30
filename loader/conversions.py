"""Conversion des valeurs saisies au format français."""

import re


def nombre(valeur) -> float | None:
    """Extrait le nombre d'un texte : « 1 470,00 € » -> 1470.0, « 2,5 h » -> 2.5, vide -> None."""
    if valeur is None:
        return None
    if isinstance(valeur, (int, float)):
        return float(valeur)
    texte = re.sub(r"\s", "", str(valeur)).replace(",", ".")
    trouve = re.search(r"-?\d+(\.\d+)?", texte)
    return float(trouve.group()) if trouve else None


def seuil(valeur: str) -> tuple[str | None, float | None]:
    """Sépare l'opérateur et la valeur : « Ud <= 1.40 W/m²K » -> ("<=", 1.4)."""
    trouve = re.search(r"(<=|>=|<|>)\s*(\d+(?:[.,]\d+)?)", valeur or "")
    if not trouve:
        return None, None
    return trouve.group(1), nombre(trouve.group(2))
