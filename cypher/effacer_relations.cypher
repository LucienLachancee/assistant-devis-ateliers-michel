// Les flèches sont reconstruites à chaque chargement.
// Sans cela, un produit qui change de catégorie garderait aussi son ancienne flèche.
MATCH ()-[relation:DANS_CATEGORIE|SOUS_CATEGORIE_DE|FOURNI_PAR|A_ACCORD|S_APPLIQUE_A|APPLIQUE|NECESSITE]->()
DELETE relation
