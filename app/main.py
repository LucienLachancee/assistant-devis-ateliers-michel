"""Application web de l'assistant devis."""

from fastapi import FastAPI

app = FastAPI(title="Assistant devis – Ateliers Michel")


@app.get("/api/sante")
def sante() -> dict:
    """Permet de vérifier que l'application répond."""
    return {"statut": "ok"}
