"""Pipeline A (activité) : nettoie le suivi Excel de Bruno et le charge dans PostgreSQL."""

import re
from datetime import date, datetime

from openpyxl import load_workbook

from app.config import DOSSIER_DATA, DOSSIER_SQL
from app.sql_db import connexion
from loader.conversions import nombre

FICHIER = (
    DOSSIER_DATA
    / "3-Donnees-Ateliers-Michel-FICTIF"
    / "01-Tableurs-de-Bruno"
    / "SUIVI DEVIS 2026 v3 FINAL (2).xlsx"
)
ONGLET = "suivi devis 2026 (vrai)"
ANNEE_PAR_DEFAUT = 2026
PREMIERE_LIGNE_DE_DONNEES = 3  # ligne 1 : mention « données fictives », ligne 2 : en-têtes

STATUTS = {
    "signé": "signe",
    "signe": "signe",
    "ok": "signe",  # choix documenté dans le README : « ok » = le client a donné son accord
    "envoyé": "envoye",
    "en attente": "en_attente",
    "perdu": "perdu",
    "à refaire": "a_refaire",
}


def nettoyer_date(valeur) -> date | None:
    """Accepte une date Excel, « 17/02/2026 », « 17-10-26 » ou « 11/10 » (année 2026)."""
    if isinstance(valeur, datetime):
        return valeur.date()
    trouve = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2}|\d{4}))?", str(valeur or "").strip())
    if not trouve:
        return None
    jour, mois, annee = trouve.groups()
    annee = int(annee) if annee else ANNEE_PAR_DEFAUT
    if annee < 100:
        annee += 2000
    try:
        return date(annee, int(mois), int(jour))
    except ValueError:
        return None


def nettoyer_numero(valeur) -> str | None:
    """Ramène « D2 », « 2026/7 » et « D2026-001 » à la forme « D2026-007 »."""
    trouve = re.fullmatch(r"D?(?:(\d{4})[-/])?(\d+)", str(valeur or "").strip(), re.IGNORECASE)
    if not trouve:
        return None
    annee, rang = trouve.groups()
    return f"D{annee or ANNEE_PAR_DEFAUT}-{int(rang):03d}"


def nettoyer_statut(valeur) -> str:
    texte = str(valeur or "").strip().lower()
    if texte.startswith("relancé"):
        return "relance"
    return STATUTS.get(texte, "inconnu")


def nettoyer_client(valeur) -> str | None:
    """Corrige les noms saisis en capitales : « MME BERTRAND-LEMOINE » -> « Mme Bertrand-Lemoine »."""
    texte = str(valeur or "").strip()
    return (texte.title() if texte.isupper() else texte) or None


def nettoyer_ligne(numero_ligne: int, ligne: tuple) -> dict | None:
    """Nettoie une ligne du suivi ; renvoie None si le numéro ou le client est illisible."""
    numero, date_brute, client, ville, objet, montant, tva, statut, relance, remarque = ligne[:10]
    propre = {
        "ligne_excel": numero_ligne,
        "numero": nettoyer_numero(numero),
        "date_devis": nettoyer_date(date_brute),
        "client": nettoyer_client(client),
        "ville": ville,
        "objet": objet,
        "montant": nombre(montant),
        "taux_tva": nombre(tva),
        "statut": nettoyer_statut(statut),
        "statut_brut": statut,
        "relance": relance is not None,  # « x », « oui » et « 2 » veulent dire : déjà relancé
        "remarque": remarque,
    }
    return propre if propre["numero"] and propre["client"] else None


def marquer_doublons(lignes: list[dict]) -> None:
    """Marque comme doublon toute ligne dont le numéro a déjà été vu plus haut dans le fichier."""
    deja_vus = set()
    for ligne in lignes:
        ligne["est_doublon"] = ligne["numero"] in deja_vus
        deja_vus.add(ligne["numero"])


def lire_suivi() -> tuple[list[dict], dict]:
    """Lit et nettoie le suivi. Renvoie les lignes propres et le rapport de nettoyage."""
    feuille = load_workbook(FICHIER, read_only=True, data_only=True)[ONGLET]
    brutes = list(enumerate(
        feuille.iter_rows(min_row=PREMIERE_LIGNE_DE_DONNEES, max_col=10, values_only=True),
        start=PREMIERE_LIGNE_DE_DONNEES,
    ))
    remplies = [(numero, ligne) for numero, ligne in brutes if any(ligne)]
    nettoyees = [nettoyer_ligne(numero, ligne) for numero, ligne in remplies]
    lignes = [ligne for ligne in nettoyees if ligne]
    marquer_doublons(lignes)

    rapport = {
        "lignes lues": len(brutes),
        "lignes vides supprimées": len(brutes) - len(remplies),
        "lignes rejetées (numéro ou client illisible)": len(remplies) - len(lignes),
        "lignes chargées": len(lignes),
        "dont doublons marqués": sum(l["est_doublon"] for l in lignes),
        "numéros corrigés": sum(b[0] != l["numero"] for (_, b), l in zip(remplies, nettoyees) if l),
        "dates converties depuis du texte": sum(
            isinstance(b[1], str) and l["date_devis"] is not None
            for (_, b), l in zip(remplies, nettoyees) if l
        ),
        "dates illisibles": sum(l["date_devis"] is None for l in lignes),
        "montants convertis depuis du texte": sum(
            isinstance(b[5], str) and l["montant"] is not None
            for (_, b), l in zip(remplies, nettoyees) if l
        ),
        "montants illisibles": sum(l["montant"] is None for l in lignes),
        "TVA absente ou « ? »": sum(l["taux_tva"] is None for l in lignes),
        "statuts vides ou inconnus": sum(l["statut"] == "inconnu" for l in lignes),
    }
    return lignes, rapport


INSERTION = """
    INSERT INTO devis_historique
        (ligne_excel, numero, date_devis, client, ville, objet, montant, taux_tva,
         statut, statut_brut, relance, remarque, est_doublon)
    VALUES
        (%(ligne_excel)s, %(numero)s, %(date_devis)s, %(client)s, %(ville)s, %(objet)s,
         %(montant)s, %(taux_tva)s, %(statut)s, %(statut_brut)s, %(relance)s,
         %(remarque)s, %(est_doublon)s)
"""


def charger_suivi() -> None:
    """Crée le schéma puis recharge tout l'historique dans une seule transaction."""
    lignes, rapport = lire_suivi()
    with connexion() as conn:
        conn.execute((DOSSIER_SQL / "schema.sql").read_text(encoding="utf-8"))
        conn.execute("DELETE FROM devis_historique")
        with conn.cursor() as curseur:
            curseur.executemany(INSERTION, lignes)

    print("Suivi des devis, rapport de nettoyage :")
    for libelle, valeur in rapport.items():
        print(f"  - {libelle} : {valeur}")
