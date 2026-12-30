# Assistant devis – Ateliers Michel

Projet d'école (Data & IA). L'objectif : transformer les notes de chantier de Bruno,
menuisier RGE près d'Angers, en devis prêt à envoyer. Toutes les données sont fictives.

## État actuel

Au démarrage, le service `loader` charge le référentiel Excel dans le graphe Neo4j
et le suivi des devis de Bruno, nettoyé, dans PostgreSQL.
L'application web ne répond pour l'instant que sur `/api/sante`.

## Lancement

Prérequis : Docker, et le dossier `data/` fourni avec le sujet placé à la racine (il n'est pas versionné).

```bash
cp .env.example .env      # puis renseigner MISTRAL_API_KEY
docker compose up --build
```

| Service | Adresse |
|---|---|
| Application | http://localhost:8000/api/sante |
| Neo4j Browser | http://localhost:7474 |
| Mailpit | http://localhost:8025 |

## Pipeline de chargement : référentiel → Neo4j

`loader/referentiels.py` lit les trois onglets de l'Excel, convertit les valeurs françaises
(`"609,00 €"` → `609.0`) puis envoie des listes aux requêtes du dossier `cypher/`.
Le chargement peut être relancé sans créer de doublon : les nœuds sont fusionnés sur leur clé
(`MERGE`) et les relations sont reconstruites.

```
(Produit)-[:FOURNI_PAR]->(Fournisseur)-[:A_ACCORD]->(Accord)
(Produit)-[:DANS_CATEGORIE]->(Categorie)-[:SOUS_CATEGORIE_DE]->(Categorie)
(Regle)-[:S_APPLIQUE_A]->(Categorie)
(Regle)-[:APPLIQUE]->(TVA)
(Produit)-[:NECESSITE]->(Contrainte)
```

Une règle est rattachée à une catégorie ; les produits situés plus bas dans la hiérarchie en héritent.

## Pipeline de chargement : suivi des devis → PostgreSQL

`loader/suivi_devis.py` nettoie le suivi 2026 de Bruno et remplit la table `devis_historique`.
Le schéma complet est dans `sql/schema.sql`.

| Donnée | Nettoyage |
|---|---|
| Numéro | `D2`, `2026/7`, `D2026-001` → `D2026-007` |
| Date | date Excel, `17/02/2026`, `17-10-26`, `11/10` (2026 par défaut) → date |
| Montant | `"8 330€"` → `8330` |
| Statut | `SIGNE`, `signé`, `ok` → `signe` ; `relancé 2x` → `relance` ; vide → `inconnu` |
| Client | noms en capitales remis en forme |
| Doublons | marqués par `est_doublon`, jamais supprimés |

Résultat du dernier passage : 101 lignes lues, 3 lignes vides supprimées, 0 rejetée, 98 chargées,
dont 3 doublons ; 53 numéros corrigés, 76 dates et 59 montants convertis depuis du texte,
23 statuts vides classés `inconnu`.

## Pipeline devis : extraction des notes

`app/extraction.py` envoie les notes et le catalogue (lu dans Neo4j) à Mistral, en un seul appel.
La réponse est un JSON imposé par le modèle Pydantic `Fiche` (`app/schemas.py`).

- Une information absente vaut `null` et apparaît dans `champs_manquants` ; une ambiguïté va dans `doutes`.
- Une référence absente du graphe est remplacée par `null`.
- L'âge du logement est calculé en Python à partir de l'année de construction.
- Si le JSON est invalide, une seule nouvelle tentative est faite, puis une erreur claire est renvoyée.

## Pipeline devis : règles et calcul

1. `cypher/regles_produit.cypher` : pour chaque ligne, le graphe remonte les catégories du produit, écarte les
   règles dont une condition manque (seuil, âge du logement, usage) et garde la plus prioritaire.
   Il renvoie aussi les contraintes de pose et l'état de l'accord fournisseur.
2. `cypher/majorations_chantier.cypher` : les majorations déclenchées par le chantier.
3. `app/calcul.py` : le prix, en `Decimal`, sans LLM.

```
fourniture = quantité × prix de vente
pose       = quantité × heures × taux horaire × (1 + somme des majorations)
```

La TVA est calculée par ligne puis ventilée par taux.

### Pourquoi 20 % pour un logement récent ou un local professionnel ?

`TVA-NEUF-AGENC-06` est accrochée à la racine « Menuiserie », avec la priorité la plus faible et sans condition d'âge ;
elle admet tous les usages. Les règles à 5,5 % et 10 % exigent une habitation de plus de 2 ans. Si le logement est récent
ou le local professionnel, elles sont écartées et il ne reste que celle à 20 % : aucun cas particulier dans la requête.

Ces étapes ne sont pas encore reliées à l'application web. L'extraction demande un compte Mistral avec un budget API actif
(sinon l'API répond « 402 »).

## Tests

```bash
docker compose up -d
uv run pytest
```

## Choix et limites

- La colonne `Coef_Uw_Thermique` mélange trois mesures : la valeur est stockée avec son type (`uw`, `ud`, `delta_r`).
- La TVA de 5,5 % indiquée sur les majorations de chantier est ignorée : une majoration suit la TVA de la ligne.
- La hiérarchie des catégories, les conditions des règles et les produits qui demandent un électricien
  ne sont pas dans l'Excel : ils sont définis dans `loader/configuration.py`.
- Le statut `ok` est compris comme « le client a donné son accord », donc `signe`. La valeur d'origine reste
  dans `statut_brut` : l'hypothèse est à confirmer avec Bruno.
- Le sujet annonce des dates en dix formats ; le fichier en contient quatre, tous pris en charge.
- La mention « doublon ? » de Bruno ne suffit pas à marquer un doublon : seul un numéro déjà vu compte.
- Le champ `acces_difficile` complète le chantier : dans le référentiel, la majoration `MAJ-CHNT-ACCES-08`
  vise l'étage sans ascenseur **ou** un accès difficile (cas de la note 01).
- Les majorations s'additionnent (25 % + 15 % = 40 %) et portent sur la pose de toutes les lignes du chantier.
- Une condition inconnue (âge, usage) ne donne jamais droit à une TVA réduite : 20 % par prudence, avec une alerte.
- « Plus de 2 ans » est strict : l'âge est calculé en années entières, un logement de 2 ans reste à 20 %.
- Une ligne hors catalogue n'a ni prix ni TVA : Bruno doit les saisir.
- Les prix sont ceux des dimensions standard ; une autre dimension déclenche l'alerte « prix à vérifier ».
- La règle `RGE-FEN-01` demande aussi Sw ≥ 0,3, mais Sw est absent du catalogue : il n'est pas vérifié.
- Les accords fournisseurs en cours finissent le 31/12/2026. Après cette date, l'assistant les signale tous expirés.
