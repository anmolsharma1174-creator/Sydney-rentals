"""Load and clean NSW Fair Trading rental bond lodgement files.

The NSW files are .xlsx with a legend/title block above the data, and the
column headers vary slightly between years. This module finds the header
row automatically, normalises column names, and returns one tidy DataFrame.

Usage:
    python src/load.py            # reads data/raw/*.xlsx -> data/processed/lodgements.parquet
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Map the many header spellings seen across years onto stable names.
COLUMN_PATTERNS = {
    "lodgement_date": r"lodg.*date|date.*lodg|^date$",
    "postcode": r"post\s*code",
    "dwelling_type": r"dwelling",
    "bedrooms": r"bed",
    "weekly_rent": r"rent",
}

DWELLING_TYPES = {
    "F": "Flat/Unit",
    "H": "House",
    "T": "Terrace/Townhouse",
    "O": "Other",
    "U": "Unknown",
}


def _find_header_row(raw: pd.DataFrame, max_scan: int = 40) -> int:
    """Return the index of the first row that looks like the column header."""
    # A real header row has one short cell per expected column. Requiring every
    # pattern to match a separate cell stops the 'Definitions' sheet (whose rows
    # read like "Postcode | Postcode of the rented premises...") from matching.
    for i in range(min(max_scan, len(raw))):
        cells = [str(c).strip().lower() for c in raw.iloc[i].tolist() if pd.notna(c)]
        cells = [c for c in cells if len(c) <= 30]
        if all(any(re.search(p, c) for c in cells) for p in COLUMN_PATTERNS.values()) and len(cells) >= 5:
            return i
    raise ValueError("Could not find a header row containing 'Postcode' and 'Rent'")


def _rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    mapping = {}
    for col in df.columns:
        name = str(col).strip().lower()
        for target, pattern in COLUMN_PATTERNS.items():
            if target not in mapping.values() and re.search(pattern, name):
                mapping[col] = target
                break
    missing = set(COLUMN_PATTERNS) - set(mapping.values())
    if missing:
        raise ValueError(f"Missing expected columns {missing}; found {list(df.columns)}")
    return df.rename(columns=mapping)[list(COLUMN_PATTERNS)]


def read_lodgement_file(path: Path) -> pd.DataFrame:
    """Read one NSW lodgement workbook (any sheet that holds the data)."""
    sheets = pd.read_excel(path, sheet_name=None, header=None, dtype=object)
    frames = []
    for sheet_name, raw in sheets.items():
        try:
            header_idx = _find_header_row(raw)
        except ValueError:
            continue  # legend-only sheet
        df = raw.iloc[header_idx + 1 :].copy()
        df.columns = raw.iloc[header_idx].tolist()
        df = df.dropna(how="all")
        frames.append(_rename_columns(df))
    if not frames:
        raise ValueError(f"No data sheet found in {path.name}")
    out = pd.concat(frames, ignore_index=True)
    out["source_file"] = path.name
    return out


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Type-cast, decode codes, and drop rows that can't be analysed."""
    df = df.copy()
    n0 = len(df)

    df["lodgement_date"] = pd.to_datetime(df["lodgement_date"], errors="coerce", dayfirst=True)
    df["postcode"] = pd.to_numeric(df["postcode"], errors="coerce").astype("Int64")
    df["weekly_rent"] = pd.to_numeric(df["weekly_rent"], errors="coerce")
    # Bedrooms use 'U' for unknown and sometimes '0' for studios.
    df["bedrooms"] = pd.to_numeric(df["bedrooms"], errors="coerce").astype("Int64")
    code = df["dwelling_type"].astype(str).str.strip().str.upper().str[:1]
    df["dwelling_type"] = code.map(DWELLING_TYPES).fillna("Unknown")

    df = df.dropna(subset=["lodgement_date", "postcode", "weekly_rent"])
    # NSW postcodes are 2000-2999 (plus 2600-2618/2900-2920 ACT border codes).
    df = df[df["postcode"].between(2000, 2999)]
    # Drop obvious entry errors; keep the band wide so real luxury rentals survive.
    df = df[df["weekly_rent"].between(50, 10_000)]
    # No de-duplication: the data has no tenancy ID, so identical rows are usually
    # genuine separate leases (e.g. two units in one building, same day, same rent).

    df["year"] = df["lodgement_date"].dt.year
    df["month"] = df["lodgement_date"].dt.to_period("M").astype(str)
    df["quarter"] = df["lodgement_date"].dt.to_period("Q").astype(str)

    print(f"clean(): kept {len(df):,} of {n0:,} rows ({n0 - len(df):,} dropped)")
    return df.reset_index(drop=True)


def load_all(raw_dir: Path = RAW) -> pd.DataFrame:
    files = sorted(raw_dir.glob("*.xlsx"))
    if not files:
        sys.exit(f"No .xlsx files in {raw_dir}. Download them from the NSW rental bond data page.")
    frames = []
    for f in files:
        df = read_lodgement_file(f)
        print(f"  {f.name}: {len(df):,} rows")
        frames.append(df)
    return clean(pd.concat(frames, ignore_index=True))


if __name__ == "__main__":
    PROCESSED.mkdir(parents=True, exist_ok=True)
    data = load_all()
    out = PROCESSED / "lodgements.parquet"
    data.to_parquet(out, index=False)
    print(f"Wrote {out.relative_to(ROOT)} ({len(data):,} rows, {data['month'].min()} to {data['month'].max()})")
