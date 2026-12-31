// Une ligne = une catégorie et le nom de sa catégorie parente.
UNWIND $lignes AS ligne
// Crée la catégorie si elle n'existe pas encore.
MERGE (enfant:Categorie {nom: ligne.nom})
// Écarte la racine, qui n'a pas de parent.
WITH enfant, ligne WHERE ligne.parent IS NOT NULL
// Crée le parent au besoin, puis la flèche qui monte vers lui.
MERGE (parent:Categorie {nom: ligne.parent})
MERGE (enfant)-[:SOUS_CATEGORIE_DE]->(parent)
