"""Point d'entrée du chargement : python -m loader."""

from loader.referentiels import charger_referentiels


def main() -> None:
    charger_referentiels()


if __name__ == "__main__":
    main()
