"""Accès à PostgreSQL."""

import psycopg
from psycopg.rows import dict_row

from app import config


def connexion() -> psycopg.Connection:
    """Ouvre une connexion ; avec « with », la transaction est validée ou annulée à la fin."""
    return psycopg.connect(**config.POSTGRES, row_factory=dict_row)
