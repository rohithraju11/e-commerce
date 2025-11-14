#!/usr/bin/env python3
"""Execute a saved SQL query against the SQLite database and print results."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Sequence


BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "ecommerce.db"
SQL_PATH = BASE_DIR / "sql" / "order_revenue_by_customer.sql"


def format_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    rows_list = [tuple(str(value) if value is not None else "" for value in row) for row in rows]
    widths = [len(header) for header in headers]
    for row in rows_list:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(value))

    line_parts = ["-" * width for width in widths]
    separator = "+".join(line_parts)

    header = " | ".join(header.ljust(widths[idx]) for idx, header in enumerate(headers))
    body = "\n".join(
        " | ".join(value.ljust(widths[idx]) for idx, value in enumerate(row))
        for row in rows_list
    )

    output = f"{header}\n{separator}\n{body}" if body else f"{header}\n{separator}\n<no rows>"
    return output


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit(
            f"Database not found at {DB_PATH}. Run scripts/ingest_sqlite.py first."
        )
    if not SQL_PATH.exists():
        raise SystemExit(f"SQL file not found at {SQL_PATH}.")

    sql_query = SQL_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(sql_query)
        headers = [description[0] for description in cursor.description]
        rows = cursor.fetchall()

    print(format_table(headers, rows))


if __name__ == "__main__":
    main()

