// Pour un produit et un chantier : la règle de TVA retenue, les contraintes et l'accord fournisseur.
// Paramètres : $ref, $age_logement_ans, $usage, $aujourdhui.

// 1. Part du produit demandé.
MATCH (p:Produit {ref: $ref})

// 2. Remonte la hiérarchie des catégories (*0.. = la catégorie elle-même puis tous ses parents)
//    et prend les règles accrochées à chaque niveau : c'est l'héritage.
MATCH (p)-[:DANS_CATEGORIE]->(:Categorie)-[:SOUS_CATEGORIE_DE*0..]->(c:Categorie)
      <-[:S_APPLIQUE_A]-(r:Regle {type: 'tva'})-[:APPLIQUE]->(t:TVA)

// 3. Ne garde que les règles dont toutes les conditions sont remplies.
WHERE
  // Le logement a plus de 2 ans, si la règle l'exige (un âge inconnu ne suffit pas).
  (NOT r.exige_logement_plus_2_ans OR coalesce($age_logement_ans > 2, false))
  // L'usage du local fait partie des usages admis ; un usage inconnu ne passe que
  // les règles qui acceptent tous les usages.
  AND ($usage IN r.usages OR ($usage IS NULL AND 'professionnel' IN r.usages))
  // Le seuil technique est respecté, si la règle en a un, et il compare bien la même mesure.
  AND (
    r.seuil_type IS NULL
    OR (r.seuil_type = p.perf_type AND r.seuil_operateur = '<=' AND p.perf_valeur <= r.seuil_valeur)
    OR (r.seuil_type = p.perf_type AND r.seuil_operateur = '>'  AND p.perf_valeur >  r.seuil_valeur)
  )

// 4. Trie par priorité et garde la première règle (1 = la plus prioritaire).
WITH p, r, t, c
ORDER BY r.priorite
LIMIT 1

// 5. Ajoute le fournisseur et son accord, s'il en a un.
MATCH (p)-[:FOURNI_PAR]->(f:Fournisseur)
OPTIONAL MATCH (f)-[:A_ACCORD]->(a:Accord)

// 6. Renvoie le produit, la règle avec sa raison, les contraintes et l'état de l'accord.
RETURN p {.*} AS produit,
       r {.*, taux: t.taux, categorie: c.nom} AS regle,
       [(p)-[:NECESSITE]->(contrainte:Contrainte) | contrainte.libelle] AS contraintes,
       f.nom AS fournisseur,
       a.remise_pct AS remise_pct,
       toString(a.date_fin) AS date_fin_accord,
       CASE
         WHEN a IS NULL THEN 'aucun'
         WHEN NOT a.actif OR a.date_fin < $aujourdhui THEN 'expire'
         WHEN a.date_fin < $aujourdhui + duration({days: 30}) THEN 'expire_bientot'
         ELSE 'actif'
       END AS etat_accord
