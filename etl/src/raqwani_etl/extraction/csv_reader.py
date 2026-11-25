import csv
from pathlib import Path
from collections.abc import Iterator


def read_header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return next(csv.reader(stream))


def read_batches(path: Path, chunksize: int, skip_rows: int = 0) -> Iterator[tuple[int, list[list[str]]]]:
    """Yield (batch number, raw string rows), skipping already committed source rows."""
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        next(reader)  # header
        for _ in range(skip_rows):
            next(reader)
        batch_number = skip_rows // chunksize + 1
        while rows := [row for _, row in zip(range(chunksize), reader)]:
            yield batch_number, rows
            batch_number += 1
