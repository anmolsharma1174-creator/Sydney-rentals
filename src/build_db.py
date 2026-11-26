"""Load the cleaned parquet into SQLite so the analysis can be done in SQL.

Usage:
    python src/build_db.py        # -> data/rentals.db
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "rentals.db"


def build(parquet: Path = ROOT / "data" / "processed" / "lodgements.parquet", db: Path = DB) -> None:
    df = pd.read_parquet(parquet)
    df["lodgement_date"] = df["lodgement_date"].dt.strftime("%Y-%m-%d")
    db.unlink(missing_ok=True)
    with sqlite3.connect(db) as con:
        con.executescript((ROOT / "sql" / "schema.sql").read_text())
        df[
            ["lodgement_date", "year", "quarter", "month", "postcode",
             "dwelling_type", "bedrooms", "weekly_rent"]
        ].to_sql("lodgements", con, if_exists="append", index=False)
        n = con.execute("SELECT COUNT(*) FROM lodgements").fetchone()[0]
    print(f"Built {db.relative_to(ROOT)} with {n:,} lodgements")


if __name__ == "__main__":
    build()
