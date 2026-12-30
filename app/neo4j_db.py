"""Accès à Neo4j : lecture des fichiers .cypher et exécution de requêtes paramétrées."""

from functools import cache

from neo4j import Driver, GraphDatabase

from app import config


@cache
def driver() -> Driver:
    """Ouvre la connexion une seule fois, au premier appel."""
    return GraphDatabase.driver(
        config.NEO4J_URI, auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
    )


@cache
def lire_cypher(nom: str) -> str:
    """Renvoie le texte du fichier cypher/<nom>.cypher."""
    return (config.DOSSIER_CYPHER / f"{nom}.cypher").read_text(encoding="utf-8")


def executer(requete: str, **parametres) -> list[dict]:
    """Exécute une requête et renvoie les lignes sous forme de dictionnaires."""
    resultat = driver().execute_query(requete, parameters_=parametres)
    return [enregistrement.data() for enregistrement in resultat.records]


def executer_fichier(nom: str, **parametres) -> list[dict]:
    """Exécute le fichier cypher/<nom>.cypher (une seule requête)."""
    return executer(lire_cypher(nom), **parametres)
