"""Point d'entrée du chargement : python -m loader."""

from app.neo4j_db import driver
from app.sql_db import connexion


def main() -> None:
    driver().verify_connectivity()
    with connexion() as conn:
        conn.execute("SELECT 1")
    print("Neo4j et PostgreSQL sont prêts.")


if __name__ == "__main__":
    main()
