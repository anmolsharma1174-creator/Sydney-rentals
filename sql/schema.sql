-- One row per new tenancy bond lodged with NSW Fair Trading.
CREATE TABLE lodgements (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    lodgement_date TEXT    NOT NULL,           -- YYYY-MM-DD
    year           INTEGER NOT NULL,
    quarter        TEXT    NOT NULL,           -- e.g. 2025Q3
    month          TEXT    NOT NULL,           -- e.g. 2025-07
    postcode       INTEGER NOT NULL,
    dwelling_type  TEXT    NOT NULL,           -- House / Flat/Unit / Terrace/Townhouse / Other / Unknown
    bedrooms       INTEGER,                    -- NULL when unknown
    weekly_rent    REAL    NOT NULL
);

CREATE INDEX idx_lodgements_postcode ON lodgements (postcode);
CREATE INDEX idx_lodgements_month    ON lodgements (month);

-- Greater Sydney residential filter used throughout the analysis.
-- Postcode bands are approximate. 'Other' is excluded because NSW says it
-- includes rented rooms, garages and car spaces; 'Unknown' can't be compared.
CREATE VIEW sydney AS
SELECT * FROM lodgements
WHERE (postcode BETWEEN 2000 AND 2234
    OR postcode BETWEEN 2555 AND 2574
    OR postcode BETWEEN 2740 AND 2786)
  AND dwelling_type IN ('House', 'Flat/Unit', 'Terrace/Townhouse');
