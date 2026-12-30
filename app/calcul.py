"""Calcul du prix, en Python pur. Les montants sont des Decimal arrondis au centime."""

from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from app.schemas import Devis, LigneDevis, Montants, Totaux, TotalTVA


def arrondir(montant: Decimal) -> Decimal:
    return montant.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def ligne_complete(ligne: LigneDevis) -> bool:
    return bool(ligne.quantite) and ligne.prix_unitaire_ht is not None and ligne.taux_tva is not None


def calculer_ligne(ligne: LigneDevis, majoration_pct: Decimal) -> Montants:
    """Fourniture = quantité × prix ; pose = quantité × heures × taux horaire × (1 + majorations)."""
    fourniture = arrondir(ligne.quantite * ligne.prix_unitaire_ht)
    pose = arrondir(
        ligne.quantite * ligne.temps_pose * ligne.taux_horaire * (1 + majoration_pct / 100)
    )
    return Montants(fourniture_ht=fourniture, pose_ht=pose, total_ht=fourniture + pose)


def calculer_totaux(devis: Devis) -> Totaux:
    """Calcule chaque ligne complète, puis les totaux avec la TVA ventilée par taux."""
    # Les majorations s'additionnent (25 % + 15 % = 40 %), elles ne se multiplient pas.
    majoration_pct = sum((m.pct for m in devis.majorations), Decimal(0))
    montants = [
        calculer_ligne(ligne, majoration_pct) if ligne_complete(ligne) else None
        for ligne in devis.lignes
    ]

    bases = defaultdict(Decimal)
    for ligne, montant in zip(devis.lignes, montants):
        if montant:
            bases[Decimal(ligne.taux_tva)] += montant.total_ht
    tva = [
        TotalTVA(taux=taux, base_ht=base, montant=arrondir(base * taux / 100))
        for taux, base in sorted(bases.items())
    ]

    total_ht = sum((t.base_ht for t in tva), Decimal(0))
    total_tva = sum((t.montant for t in tva), Decimal(0))
    return Totaux(
        lignes=montants,
        majoration_pct=majoration_pct,
        total_ht=total_ht,
        tva=tva,
        total_tva=total_tva,
        total_ttc=total_ht + total_tva,
        complet=bool(montants) and all(montants),
    )
