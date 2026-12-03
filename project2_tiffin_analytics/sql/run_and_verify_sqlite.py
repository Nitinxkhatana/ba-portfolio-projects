"""Load Project 2 CSVs into an in-memory SQLite database and execute all SQL queries."""

from __future__ import annotations

import csv
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQL_FILE = Path(__file__).resolve().parent / "02_funnel_and_revenue_queries.sql"


def load_csv(conn: sqlite3.Connection, table: str, csv_path: Path, int_cols: set[str], float_cols: set[str]) -> None:
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        placeholders = ", ".join(["?"] * len(cols))
        col_defs = ", ".join(cols)
        conn.execute(f"CREATE TABLE {table} ({col_defs})")
        rows = []
        for row in reader:
            parsed = []
            for c in cols:
                v = row[c]
                if c in int_cols:
                    parsed.append(int(v))
                elif c in float_cols:
                    parsed.append(float(v))
                else:
                    parsed.append(v)
            rows.append(parsed)
        conn.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)


def main() -> None:
    conn = sqlite3.connect(":memory:")
    load_csv(conn, "customers", DATA_DIR / "customers.csv", set(), set())
    load_csv(
        conn,
        "orders",
        DATA_DIR / "orders.csv",
        {"qty_meals"},
        {"gross_amount_inr", "discount_inr", "net_revenue_inr", "food_cost_inr", "delivery_cost_inr"},
    )
    load_csv(
        conn,
        "funnel_events",
        DATA_DIR / "funnel_events.csv",
        {"visited_site", "viewed_menu", "added_to_cart", "started_checkout", "completed_order"},
        set(),
    )

    raw_sql = SQL_FILE.read_text(encoding="utf-8")
    statements = [s.strip() for s in raw_sql.split(";") if s.strip() and not all(line.startswith("--") or not line.strip() for line in s.splitlines())]

    for idx, stmt in enumerate(statements, start=1):
        lines = [l for l in stmt.splitlines() if l.strip()]
        header = next((l for l in lines if l.startswith("-- Q")), f"Query {idx}")
        print(f"\n=== {header} ===")
        cur = conn.execute(stmt)
        headers = [d[0] for d in cur.description]
        print(" | ".join(headers))
        for row in cur.fetchall():
            print(" | ".join(str(x) for x in row))


if __name__ == "__main__":
    main()
