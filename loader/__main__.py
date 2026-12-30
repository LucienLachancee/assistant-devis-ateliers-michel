"""Point d'entrée du chargement : python -m loader."""

from loader.referentiels import charger_referentiels
from loader.suivi_devis import charger_suivi


def main() -> None:
    charger_referentiels()
    charger_suivi()


if __name__ == "__main__":
    main()
