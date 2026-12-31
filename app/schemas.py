"""Modèles des données qui circulent dans l'application."""

from typing import Literal

from pydantic import BaseModel

Usage = Literal["habitation", "professionnel", "mixte"]


# --- Fiche extraite des notes de chantier -----------------------------------------

class Client(BaseModel):
    nom: str | None = None
    ville: str | None = None


class Chantier(BaseModel):
    annee_construction: int | None = None
    age_logement_ans: int | None = None
    usage: Usage | None = None
    etage: int | None = None
    ascenseur: bool | None = None
    acces_difficile: bool | None = None
    depose: bool | None = None
    hyper_centre: bool | None = None


class LigneFiche(BaseModel):
    ref_catalogue: str | None = None
    description: str
    quantite: int | None = None
    dimensions: str | None = None
    options: str | None = None
    usage: Literal["habitation", "professionnel"] | None = None


class Infos(BaseModel):
    budget: str | None = None
    delai: str | None = None
    remarques: str | None = None


class Fiche(BaseModel):
    client: Client
    chantier: Chantier
    lignes: list[LigneFiche]
    infos: Infos
    champs_manquants: list[str]
    doutes: list[str]
