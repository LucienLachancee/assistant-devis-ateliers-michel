// Une ligne = une contrainte de pose et les références concernées.
UNWIND $lignes AS ligne
MERGE (c:Contrainte {code: ligne.code})
SET c.libelle = ligne.libelle
// Relie chaque produit dont la référence figure dans la liste.
WITH c, ligne
MATCH (p:Produit) WHERE p.ref IN ligne.produits
MERGE (p)-[:NECESSITE]->(c)
