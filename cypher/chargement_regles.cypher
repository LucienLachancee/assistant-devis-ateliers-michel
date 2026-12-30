// Une ligne = une règle de TVA et la catégorie à laquelle elle se rattache.
UNWIND $lignes AS ligne
MERGE (r:Regle {code: ligne.code})
SET r.type = 'tva',
    r.libelle = ligne.libelle,
    r.priorite = ligne.priorite,
    // Seuil technique : par exemple uw <= 1.30 (vide si la règle n'a pas de seuil).
    r.seuil_type = ligne.seuil_type,
    r.seuil_operateur = ligne.seuil_operateur,
    r.seuil_valeur = ligne.seuil_valeur,
    // Conditions sur le chantier.
    r.exige_logement_plus_2_ans = ligne.exige_logement_plus_2_ans,
    r.usages = ligne.usages,
    r.mention = ligne.mention,
    r.source = ligne.source
// Un nœud par taux, partagé par toutes les règles qui l'appliquent.
MERGE (t:TVA {taux: ligne.taux})
MERGE (r)-[:APPLIQUE]->(t)
// La règle vise une catégorie, tous les produits situés dessous en héritent.
WITH r, ligne
MATCH (c:Categorie {nom: ligne.categorie})
MERGE (r)-[:S_APPLIQUE_A]->(c)
