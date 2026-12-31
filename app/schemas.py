"""Modèles des données qui circulent dans l'application."""

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field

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


# --- Devis --------------------------------------------------------------------------

class Majoration(BaseModel):
    code: str
    libelle: str
    pct: Decimal
    mention: str


class InfosAtelier(BaseModel):
    """Informations réservées à Bruno, jamais reprises sur le devis du client."""

    fournisseur: str
    etat_accord: Literal["aucun", "actif", "expire_bientot", "expire"]
    date_fin_accord: str | None = None
    remise_pct: Decimal
    achat_unitaire_ht: Decimal


class LigneDevis(BaseModel):
    ref_produit: str | None = None
    description: str
    # Valeurs modifiables par Bruno ; prix et TVA sont vides pour une ligne hors catalogue.
    quantite: Annotated[Decimal, Field(ge=0, le=10_000, decimal_places=2)] | None = None
    prix_unitaire_ht: Annotated[Decimal, Field(ge=0, le=1_000_000, decimal_places=2)] | None = None
    temps_pose: Annotated[Decimal, Field(ge=0, le=1_000, decimal_places=2)] = Decimal(0)
    taux_horaire: Annotated[Decimal, Field(ge=0, le=1_000, decimal_places=2)] = Decimal(0)
    taux_tva: Literal["5.5", "10", "20"] | None = None
    # Règle de TVA retenue par le graphe.
    regle_code: str | None = None
    regle_taux: Literal["5.5", "10", "20"] | None = None
    regle_raison: str | None = None
    regle_mention: str | None = None
    contraintes: list[str] = []
    alertes: list[str] = []
    atelier: InfosAtelier | None = None


class Montants(BaseModel):
    """Résultat du calcul d'une ligne."""

    fourniture_ht: Decimal
    pose_ht: Decimal
    total_ht: Decimal


class TotalTVA(BaseModel):
    taux: Decimal
    base_ht: Decimal
    montant: Decimal


class Totaux(BaseModel):
    lignes: list[Montants | None]  # None quand la ligne est incomplète
    majoration_pct: Decimal
    total_ht: Decimal
    tva: list[TotalTVA]
    total_tva: Decimal
    total_ttc: Decimal
    complet: bool


class Devis(BaseModel):
    lignes: list[LigneDevis]
    majorations: list[Majoration]
    alertes: list[str] = []
