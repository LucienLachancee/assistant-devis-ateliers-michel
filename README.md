# Assistant devis – Ateliers Michel

Projet d'école (Data & IA). L'objectif : transformer les notes de chantier de Bruno,
menuisier RGE près d'Angers, en devis prêt à envoyer. Toutes les données sont fictives.

## État actuel

Au démarrage, le service `loader` charge le référentiel Excel dans le graphe Neo4j.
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
