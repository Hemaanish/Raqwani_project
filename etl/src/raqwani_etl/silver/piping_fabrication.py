"""Piping and Fabrication Silver pipeline."""

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import piping_fabrication_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    return run_division("piping_fabrication", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
