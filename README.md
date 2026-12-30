# Assistant devis – Ateliers Michel

Projet d'école (Data & IA). L'objectif : transformer les notes de chantier de Bruno,
menuisier RGE près d'Angers, en devis prêt à envoyer. Toutes les données sont fictives.

## État actuel

Les services démarrent ; l'application ne répond pour l'instant que sur `/api/sante`.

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
