"""Run every named query in sql/analysis.sql and save each result to outputs/.

Usage:
    python src/run_queries.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "rentals.db"
OUT = ROOT / "outputs"


def named_queries(path: Path) -> dict[str, str]:
    text = path.read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    pd.set_option("display.width", 120)
    with sqlite3.connect(DB) as con:
        for name, sql in named_queries(ROOT / "sql" / "analysis.sql").items():
            df = pd.read_sql_query(sql, con)
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"\n=== {name} ({len(df)} rows) ===")
            print(df.head(10).to_string(index=False))
