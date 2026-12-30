// Une ligne = l'accord commercial d'un fournisseur.
UNWIND $lignes AS ligne
// L'accord est identifié par son fournisseur (un seul accord par fournisseur).
MERGE (a:Accord {fournisseur: ligne.fournisseur})
SET a.remise_pct = ligne.remise_pct,
    a.actif = ligne.actif,
    a.date_fin = ligne.date_fin
// Relie l'accord au fournisseur qui porte le même nom.
WITH a
MATCH (f:Fournisseur) WHERE f.nom = a.fournisseur
MERGE (f)-[:A_ACCORD]->(a)
