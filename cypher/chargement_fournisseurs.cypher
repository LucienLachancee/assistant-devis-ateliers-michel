// Un nœud par nom de fournisseur.
UNWIND $noms AS nom
MERGE (:Fournisseur {nom: nom})
