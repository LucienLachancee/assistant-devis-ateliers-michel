"""Étape 2 : applique les règles du graphe à la fiche et prépare les lignes du devis."""

import re
from datetime import date
from decimal import Decimal

from app.extraction import calculer_age
from app.neo4j_db import executer_fichier
from app.schemas import Chantier, Devis, Fiche, InfosAtelier, LigneDevis, LigneFiche, Majoration

NOMS_MESURES = {"uw": "Uw", "ud": "Ud", "delta_r": "ΔR"}


def chercher_regles(ref: str, age: int | None, usage: str | None, aujourdhui: date) -> dict | None:
    """Interroge le graphe pour un produit ; None si la référence n'existe pas."""
    lignes = executer_fichier(
        "regles_produit", ref=ref, age_logement_ans=age, usage=usage, aujourdhui=aujourdhui
    )
    return lignes[0] if lignes else None


def chercher_majorations(chantier: Chantier) -> list[Majoration]:
    lignes = executer_fichier(
        "majorations_chantier",
        depose=chantier.depose,
        etage=chantier.etage,
        ascenseur=chantier.ascenseur,
        acces_difficile=chantier.acces_difficile,
        hyper_centre=chantier.hyper_centre,
    )
    return [Majoration(**ligne) for ligne in lignes]


def usage_de_la_ligne(ligne: LigneFiche, chantier: Chantier) -> str | None:
    """L'usage de la ligne, sinon celui du chantier ; un chantier mixte non précisé reste inconnu."""
    if ligne.usage:
        return ligne.usage
    return None if chantier.usage == "mixte" else chantier.usage


def mesures(dimensions: str | None) -> list[float]:
    """« 125 x 115 cm » -> [115, 125]. Une valeur sous 10 est lue en mètres (2,40 -> 240)."""
    nombres = [float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", dimensions or "")]
    return sorted(round(n * 100, 1) if n < 10 else n for n in nombres)


def nombre_fr(valeur: float) -> str:
    return f"{valeur:.2f}".replace(".", ",")


def expliquer_regle(regle: dict, produit: dict, age: int | None, usage: str | None) -> str:
    """Raison du choix de la règle, affichée à Bruno."""
    raisons = [f"règle de la catégorie « {regle['categorie']} »"]
    if regle.get("seuil_type"):  # Neo4j ne stocke pas les propriétés vides
        mesure = NOMS_MESURES[regle["seuil_type"]]
        operateur = "≤" if regle["seuil_operateur"] == "<=" else regle["seuil_operateur"]
        raisons.append(
            f"{mesure} {nombre_fr(produit['perf_valeur'])} {operateur} {nombre_fr(regle['seuil_valeur'])}"
        )
    if usage:
        raisons.append(f"usage {usage}")
    if age is not None:
        raisons.append(f"logement de {age} an{'s' if age > 1 else ''}")
    return ", ".join(raisons)


def alertes_de_ligne(ligne: LigneFiche, resultat: dict) -> list[str]:
    alertes = []
    if ligne.quantite is None:
        alertes.append("Quantité à compléter.")
    standard = resultat["produit"]["dimensions_standard"]
    if mesures(ligne.dimensions) and mesures(ligne.dimensions) != mesures(standard):
        alertes.append(f"Prix à vérifier : {ligne.dimensions} demandé, prix établi pour {standard}.")
    if resultat["etat_accord"] == "expire":
        alertes.append(f"Accord {resultat['fournisseur']} expiré ({resultat['date_fin_accord']}).")
    if resultat["etat_accord"] == "expire_bientot":
        alertes.append(
            f"Accord {resultat['fournisseur']} : expire bientôt ({resultat['date_fin_accord']})."
        )
    return alertes


def infos_atelier(resultat: dict) -> InfosAtelier:
    """Prix d'achat réel de Bruno : la remise ne compte que si l'accord est en cours."""
    accord_en_cours = resultat["etat_accord"] in ("actif", "expire_bientot")
    remise = Decimal(str(resultat["remise_pct"])) if accord_en_cours else Decimal(0)
    achat = Decimal(str(resultat["produit"]["prix_achat"])) * (1 - remise / 100)
    return InfosAtelier(
        fournisseur=resultat["fournisseur"],
        etat_accord=resultat["etat_accord"],
        date_fin_accord=resultat["date_fin_accord"],
        remise_pct=remise,
        achat_unitaire_ht=achat.quantize(Decimal("0.01")),
    )


def decrire(ligne: LigneFiche, nom: str) -> str:
    """Texte de la ligne sur le devis : désignation, dimensions demandées et options."""
    return " – ".join(texte for texte in (nom, ligne.dimensions, ligne.options) if texte)


def preparer_ligne(ligne: LigneFiche, chantier: Chantier, aujourdhui: date) -> LigneDevis:
    usage = usage_de_la_ligne(ligne, chantier)
    resultat = None
    if ligne.ref_catalogue:
        resultat = chercher_regles(ligne.ref_catalogue, chantier.age_logement_ans, usage, aujourdhui)
    if resultat is None:
        return LigneDevis(
            description=decrire(ligne, ligne.description),
            quantite=ligne.quantite,
            alertes=["Hors catalogue : prix et TVA à compléter par Bruno."],
        )

    produit, regle = resultat["produit"], resultat["regle"]
    taux = f"{regle['taux']:g}"
    return LigneDevis(
        ref_produit=produit["ref"],
        description=decrire(ligne, produit["nom"]),
        quantite=ligne.quantite,
        prix_unitaire_ht=str(produit["prix_vente"]),
        temps_pose=str(produit["temps_pose"]),
        taux_horaire=str(produit["taux_horaire"]),
        taux_tva=taux,
        regle_code=regle["code"],
        regle_taux=taux,
        regle_raison=expliquer_regle(regle, produit, chantier.age_logement_ans, usage),
        regle_mention=regle["mention"],
        contraintes=resultat["contraintes"],
        alertes=alertes_de_ligne(ligne, resultat),
        atelier=infos_atelier(resultat),
    )


def alertes_du_chantier(fiche: Fiche) -> list[str]:
    """Informations manquantes qui changent la TVA ou le temps de pose."""
    chantier = fiche.chantier
    alertes = []
    if chantier.age_logement_ans is None:
        alertes.append("Âge du logement inconnu : TVA à 20 % par prudence, à confirmer.")
    if any(usage_de_la_ligne(ligne, chantier) is None for ligne in fiche.lignes):
        alertes.append("Usage (habitation ou professionnel) non précisé : TVA à 20 % par prudence.")
    if (chantier.etage or 0) >= 2 and chantier.ascenseur is None:
        alertes.append("Ascenseur non renseigné : la majoration d'accès n'est pas appliquée.")
    return alertes


def preparer_devis(fiche: Fiche, aujourdhui: date | None = None) -> Devis:
    """Fiche corrigée par Bruno -> proposition de devis, encore modifiable."""
    aujourdhui = aujourdhui or date.today()
    calculer_age(fiche.chantier, aujourdhui)
    return Devis(
        lignes=[preparer_ligne(ligne, fiche.chantier, aujourdhui) for ligne in fiche.lignes],
        majorations=chercher_majorations(fiche.chantier),
        alertes=alertes_du_chantier(fiche),
    )
