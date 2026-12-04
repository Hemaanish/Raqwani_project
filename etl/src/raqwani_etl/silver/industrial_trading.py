"""Industrial Trading Silver pipeline."""

from raqwani_etl.silver.division_runner import run_division
from raqwani_etl.silver import industrial_trading_transformation as transformation


def main(argv: list[str] | None = None) -> int:
    return run_division("trading", transformation, argv)


if __name__ == "__main__":
    raise SystemExit(main())
