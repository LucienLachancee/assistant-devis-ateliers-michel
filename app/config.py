"""Configuration lue dans les variables d'environnement (ou dans le fichier .env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"
DOSSIER_CYPHER = RACINE / "cypher"
DOSSIER_SQL = RACINE / "sql"
DOSSIER_STATIC = RACINE / "static"

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL") or "mistral-small-latest"

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "ateliers-michel")

POSTGRES = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "dbname": os.getenv("POSTGRES_DB", "ateliers"),
    "user": os.getenv("POSTGRES_USER", "ateliers"),
    "password": os.getenv("POSTGRES_PASSWORD", "ateliers-michel"),
}

SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
