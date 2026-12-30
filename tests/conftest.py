"""Outils partagés par les tests."""

import pytest
from neo4j.exceptions import AuthError, ServiceUnavailable

from app.neo4j_db import driver, executer


@pytest.fixture(scope="session")
def graphe():
    """Donne accès au graphe chargé ; les tests sont ignorés si Neo4j n'est pas démarré."""
    try:
        driver().verify_connectivity()
    except (ServiceUnavailable, AuthError) as erreur:
        pytest.skip(f"Neo4j indisponible (lancer docker compose up) : {erreur}")
    return executer
