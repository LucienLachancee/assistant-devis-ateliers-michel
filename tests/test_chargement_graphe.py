"""Contenu du graphe après chargement (base Neo4j du docker compose)."""


def compter(graphe, etiquette: str) -> int:
    requete = "MATCH (n) WHERE $etiquette IN labels(n) RETURN count(n) AS nb"
    return graphe(requete, etiquette=etiquette)[0]["nb"]


def test_nombre_de_noeuds(graphe):
    attendus = {"Produit": 14, "Regle": 6, "Majoration": 3, "Accord": 5, "TVA": 3, "Categorie": 12}
    assert {nom: compter(graphe, nom) for nom in attendus} == attendus


def test_chaque_produit_a_une_categorie_et_un_fournisseur(graphe):
    lignes = graphe("""
        MATCH (p:Produit)
        RETURN p.ref AS ref, count { (p)-[:DANS_CATEGORIE]->() } AS categories,
               count { (p)-[:FOURNI_PAR]->() } AS fournisseurs
    """)
    assert all(l["categories"] == 1 and l["fournisseurs"] == 1 for l in lignes)


def test_prix_de_vente_coherent_avec_la_marge(graphe):
    lignes = graphe("MATCH (p:Produit) RETURN p.prix_achat * p.coef_marge AS calcule, p.prix_vente AS lu")
    assert all(abs(l["calcule"] - l["lu"]) < 0.01 for l in lignes)
