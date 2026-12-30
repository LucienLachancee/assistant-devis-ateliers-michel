// Une ligne = une majoration du temps de pose.
UNWIND $lignes AS ligne
MERGE (m:Majoration {code: ligne.code})
// Pas de flèche vers TVA : une majoration suit la TVA de la ligne de devis.
SET m += ligne
