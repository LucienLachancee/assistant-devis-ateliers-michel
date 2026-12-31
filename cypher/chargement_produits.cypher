// Une ligne = un produit du catalogue, déjà nettoyé par Python.
UNWIND $lignes AS ligne
// MERGE porte sur la clé seule : relancer le chargement met à jour au lieu de dupliquer.
MERGE (p:Produit {ref: ligne.ref})
// Copie toutes les propriétés de la ligne sur le nœud.
SET p += ligne
// Flèche vers la catégorie : même nom de catégorie.
WITH p
MATCH (c:Categorie) WHERE c.nom = p.categorie
MERGE (p)-[:DANS_CATEGORIE]->(c)
// Flèche vers le fournisseur : même nom de fournisseur.
WITH p
MATCH (f:Fournisseur) WHERE f.nom = p.fournisseur
MERGE (p)-[:FOURNI_PAR]->(f)
