"""Ecotech Shutdown and Industrial Services Silver pipeline."""

import sys

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import ecotech_shutdown_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    arguments = argv if argv is not None else sys.argv[1:]
    if "--help" not in arguments and "-h" not in arguments:
        transformation.set_validation_context(
            transformation.load_validation_context(migrate_silver_schema="--dry-run" not in arguments)
        )
    return run_division("ecotech", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
