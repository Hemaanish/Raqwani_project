"""Healthcare and Medical Supplies Silver pipeline."""

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import healthcare_medical_supplies_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    return run_division("healthcare_medical_supplies", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
