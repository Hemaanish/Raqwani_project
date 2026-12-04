"""Ecotech Shutdown and Industrial Services Silver pipeline."""

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import ecotech_shutdown_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    return run_division("ecotech", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
