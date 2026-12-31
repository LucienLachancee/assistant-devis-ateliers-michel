// Liste tous les produits, dans un ordre stable (par catégorie puis par référence).
MATCH (p:Produit)
RETURN p.ref AS ref,
       p.nom AS nom,
       p.categorie AS categorie,
       p.dimensions_standard AS dimensions_standard
ORDER BY categorie, ref
