"""Heavy Equipment Rental Silver pipeline."""

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import heavy_equipment_rental_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    return run_division("heavy_equipment_rental", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
