"""Convert a CSV file with a header row into a JSON array."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Iterable, Sequence

from csvstore import SqliteStore


class ConversionError(Exception):
    """Raised when the CSV input cannot be converted."""


def read_rows(path: Path, encoding: str = "utf-8") -> list[dict[str, str]]:
    """Read a headered CSV file into a list of trimmed string records."""
    if not path.is_file():
        raise ConversionError(f"input not found: {path}")
    with path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ConversionError("missing header row")
        headers = [name.strip() for name in reader.fieldnames]
        if not all(headers):
            raise ConversionError("blank header cell")
        if len(set(headers)) != len(headers):
            raise ConversionError("duplicate header cell")
        reader.fieldnames = headers
        rows: list[dict[str, str]] = []
        for index, row in enumerate(reader, start=2):
            extra = row.pop(None, None)
            if extra is not None:
                raise ConversionError(f"row {index}: too many columns")
            rows.append({key: (value or "").strip() for key, value in row.items()})
        return rows


def to_json(rows: Iterable[dict[str, str]], indent: int | None = None) -> str:
    """Serialise records to a JSON array, keeping non-ASCII text intact."""
    return json.dumps(list(rows), indent=indent, ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="csv2json", description=__doc__)
    parser.add_argument("source", type=Path, help="CSV file with a header row")
    parser.add_argument("--out", type=Path, help="write JSON here instead of stdout")
    parser.add_argument("--indent", type=int, default=None, help="pretty-print with N spaces")
    parser.add_argument("--encoding", default="utf-8", help="text encoding (default: utf-8)")
    parser.add_argument("--sqlite", type=Path, help="also store rows in this sqlite file")
    parser.add_argument("--table", default="rows", help="sqlite table name (default: rows)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = read_rows(args.source, args.encoding)
        payload = to_json(rows, args.indent)
        if args.out:
            args.out.write_text(payload + "\n", encoding="utf-8")
        else:
            sys.stdout.write(payload + "\n")
        if args.sqlite:
            SqliteStore(args.sqlite, args.table).replace(rows)
    except ConversionError as exc:
        print(f"csv2json: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
