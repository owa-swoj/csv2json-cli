"""Small sqlite mirror for converted CSV rows."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Sequence

_IDENTIFIER_OK = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


def quote_identifier(name: str) -> str:
    """Return a quoted sqlite identifier, rejecting anything unsafe."""
    if not name or not set(name) <= _IDENTIFIER_OK:
        raise ValueError(f"invalid sqlite identifier: {name!r}")
    if name[0].isdigit():
        raise ValueError(f"identifier must not start with a digit: {name!r}")
    return '"' + name + '"'


class SqliteStore:
    """Drop and rebuild one table so the mirror matches the CSV exactly."""

    def __init__(self, path: Path, table: str = "rows") -> None:
        self.path = Path(path)
        self.table = table
        self.table_sql = quote_identifier(table)

    def connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(self.path)

    def columns_for(self, rows: Sequence[dict[str, str]]) -> list[str]:
        """Validate and return the column order taken from the first row."""
        if not rows:
            raise ValueError("no rows to store")
        columns = list(rows[0].keys())
        for name in columns:
            quote_identifier(name)
        return columns

    def replace(self, rows: Sequence[dict[str, str]]) -> int:
        columns = self.columns_for(rows)
        column_sql = ", ".join(quote_identifier(name) + " TEXT NOT NULL" for name in columns)
        insert_sql = (
            f"INSERT INTO {self.table_sql} ("
            + ", ".join(quote_identifier(name) for name in columns)
            + f") VALUES ({', '.join('?' for _ in columns)})"
        )
        with self.connect() as conn:
            conn.execute(f"DROP TABLE IF EXISTS {self.table_sql}")
            conn.execute(f"CREATE TABLE {self.table_sql} ({column_sql})")
            conn.executemany(insert_sql, [tuple(row[name] for name in columns) for row in rows])
            conn.commit()
        return len(rows)

    def count(self) -> int:
        with self.connect() as conn:
            cursor = conn.execute(f"SELECT COUNT(*) FROM {self.table_sql}")
            return int(cursor.fetchone()[0])
