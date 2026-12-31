// Une contrainte d'unicité par clé métier : pas de doublon, et une recherche rapide par clé.
// IF NOT EXISTS permet de relancer le chargement sans erreur.
CREATE CONSTRAINT produit_ref IF NOT EXISTS FOR (p:Produit) REQUIRE p.ref IS UNIQUE;
CREATE CONSTRAINT fournisseur_nom IF NOT EXISTS FOR (f:Fournisseur) REQUIRE f.nom IS UNIQUE;
CREATE CONSTRAINT accord_fournisseur IF NOT EXISTS FOR (a:Accord) REQUIRE a.fournisseur IS UNIQUE;
CREATE CONSTRAINT categorie_nom IF NOT EXISTS FOR (c:Categorie) REQUIRE c.nom IS UNIQUE;
CREATE CONSTRAINT regle_code IF NOT EXISTS FOR (r:Regle) REQUIRE r.code IS UNIQUE;
CREATE CONSTRAINT tva_taux IF NOT EXISTS FOR (t:TVA) REQUIRE t.taux IS UNIQUE;
CREATE CONSTRAINT majoration_code IF NOT EXISTS FOR (m:Majoration) REQUIRE m.code IS UNIQUE;
CREATE CONSTRAINT contrainte_code IF NOT EXISTS FOR (c:Contrainte) REQUIRE c.code IS UNIQUE
