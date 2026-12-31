"""Pipeline A (graphe) : lit le référentiel Excel, le nettoie et le charge dans Neo4j."""

from datetime import date

from openpyxl import load_workbook

from app.config import DOSSIER_DATA
from app.neo4j_db import executer, executer_fichier, lire_cypher
from loader.configuration import (
    CATEGORIES,
    CONTRAINTES,
    DECLENCHEURS_MAJORATION,
    REGLES_TVA,
    TYPE_PERFORMANCE,
)
from loader.conversions import nombre, seuil

FICHIER = DOSSIER_DATA / "2-Referentiels-Ateliers-Michel.xlsx"


def lire_onglet(classeur, nom: str) -> list[dict]:
    """Transforme un onglet en liste de dictionnaires {en-tête: valeur}, sans les lignes vides."""
    entetes, *lignes = classeur[nom].iter_rows(values_only=True)
    return [dict(zip(entetes, ligne)) for ligne in lignes if any(ligne)]


def nettoyer_produit(ligne: dict) -> dict:
    categorie = ligne["Categorie"].strip()
    if categorie not in CATEGORIES:
        raise ValueError(f"Catégorie inconnue : {categorie} ({ligne['Ref_Produit']})")
    return {
        "ref": ligne["Ref_Produit"].strip(),
        "nom": ligne["Designation"].strip(),
        "categorie": categorie,
        "fournisseur": ligne["Fournisseur"].strip(),
        "dimensions_standard": ligne["Dimensions_Standard"],
        "prix_achat": nombre(ligne["Prix_Achat_HT"]),
        "coef_marge": nombre(ligne["Coefficient_Marge"]),
        "prix_vente": nombre(ligne["Prix_Vente_Base_HT"]),
        "temps_pose": nombre(ligne["Temps_Pose_Heures"]),
        "taux_horaire": nombre(ligne["Taux_Horaire_Pose_HT"]),
        "perf_type": TYPE_PERFORMANCE.get(categorie),
        "perf_valeur": nombre(ligne["Coef_Uw_Thermique"]),
        "source": ligne["Source_Catalogue"],
    }


def nettoyer_regle(ligne: dict) -> dict:
    operateur, valeur = seuil(ligne["Seuil_Technique_Uw"])
    return {
        "code": ligne["Code_Regle"],
        "libelle": ligne["Categorie_Regle"],
        "taux": nombre(ligne["Taux_TVA_Applicable"]),
        "seuil_operateur": operateur,
        "seuil_valeur": valeur,
        "mention": ligne["Mention_Obligatoire_Devis"],
        "source": ligne["Source_Reglementaire"],
        **REGLES_TVA[ligne["Code_Regle"]],
    }


def nettoyer_majoration(ligne: dict) -> dict:
    # La colonne TVA est ignorée : une majoration suit la TVA de la ligne de devis.
    return {
        "code": ligne["Code_Regle"],
        "libelle": ligne["Categorie_Regle"],
        "pct": nombre(ligne["Majoration_Temps_Pose_Pct"]),
        "declencheur": DECLENCHEURS_MAJORATION[ligne["Code_Regle"]],
        "mention": ligne["Mention_Obligatoire_Devis"],
        "source": ligne["Source_Reglementaire"],
    }


def nettoyer_accord(ligne: dict) -> dict:
    return {
        "fournisseur": ligne["Fournisseur"].strip(),
        "actif": ligne["Accord_Actif"].strip().lower() == "oui",
        "remise_pct": nombre(ligne["Remise_Negociee_Pct"]),
        "date_fin": date.fromisoformat(str(ligne["Date_Fin_Accord"])[:10]),
    }


def executer_plusieurs(nom: str) -> None:
    """Exécute un fichier .cypher contenant plusieurs requêtes séparées par « ; »."""
    for requete in lire_cypher(nom).split(";"):
        if requete.strip():
            executer(requete)


def charger_referentiels() -> None:
    classeur = load_workbook(FICHIER, read_only=True, data_only=True)
    produits = [nettoyer_produit(l) for l in lire_onglet(classeur, "Grille_Tarifs_Fournisseurs")]
    toutes_les_regles = lire_onglet(classeur, "Regles_RGE_2026")
    regles = [nettoyer_regle(l) for l in toutes_les_regles if l["Code_Regle"] in REGLES_TVA]
    majorations = [
        nettoyer_majoration(l) for l in toutes_les_regles
        if l["Code_Regle"] in DECLENCHEURS_MAJORATION
    ]
    accords = [nettoyer_accord(l) for l in lire_onglet(classeur, "Accords_Fournisseurs")]
    categories = [{"nom": nom, "parent": parent} for nom, parent in CATEGORIES.items()]
    # Tous les fournisseurs, y compris ceux qui n'ont pas d'accord (fabrication interne).
    fournisseurs = sorted({p["fournisseur"] for p in produits} | {a["fournisseur"] for a in accords})

    executer_plusieurs("contraintes")
    executer_fichier("effacer_relations")
    executer_fichier("chargement_categories", lignes=categories)
    executer_fichier("chargement_fournisseurs", noms=fournisseurs)
    executer_fichier("chargement_accords", lignes=accords)
    executer_fichier("chargement_produits", lignes=produits)
    executer_fichier("chargement_regles", lignes=regles)
    executer_fichier("chargement_majorations", lignes=majorations)
    executer_fichier("chargement_contraintes_pose", lignes=CONTRAINTES)

    print(
        f"Référentiel chargé : {len(produits)} produits, {len(regles)} règles de TVA, "
        f"{len(majorations)} majorations, {len(accords)} accords, {len(categories)} catégories."
    )
