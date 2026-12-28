# Sydney Rental Market 2023–2025

**Live dashboard:** [Sydney Rental Market 2023–2025 on Tableau Public](https://public.tableau.com/app/profile/anmol.sharma5862/viz/SydneyRentalMarket20232025/SydneyRentalMarket)

## Problem

Sydney renters, and the agents and analysts who advise them, need to know where rents are rising fastest and what a given budget gets in different suburbs and property types. Listing sites show asking prices one property at a time, not the market-wide trend. This project uses NSW Fair Trading rental bond lodgements for 2023–2025 (626,602 new leases in Greater Sydney) to measure what new tenants actually paid, by postcode, dwelling type and number of bedrooms.

## Recommendation

- **Budget for rises above the yearly average.** The median weekly rent for a new lease rose from **$675 in 2023** to **$730 in 2024** and **$750 in 2025**: up **11%** in two years and **2.7%** in the last year.
- **Expect the steepest rises at both ends of the market.** For 2-bedroom flats, the biggest rises from 2024 to 2025 included the Northern Beaches (**Manly +14.7%**, Mona Vale and Collaroy **+13.3%**) and cheaper south-west suburbs (**Ashcroft +13.3%**, **Cabramatta +12.5%**). Budget suburbs are not a safe hedge against rising rents.
- **A house can cost less than a flat with the same number of bedrooms.** A 3-bedroom house had a median of **$720** a week against **$1,100** for a 3-bedroom flat, and at 4+ bedrooms it was **$900** against **$1,390**. Houses tend to be further out, so families who can commute get much more space for their money.
- **Flat rents are rising fastest.** Flat medians rose **15%** from 2023 to 2025 ($650 to $750), against **11%** for houses ($700 to $780) and terraces ($720 to $800). At every size from 1 bedroom up, flats are also the dearest option.

## Data and method

- **Source:** NSW Fair Trading rental bond lodgement data, January 2023 – December 2025, filtered to Greater Sydney postcodes.
- **Measure:** median weekly rent at the time a new bond is lodged. This shows new leases only, not rent increases for sitting tenants.
- **Year-on-year changes** compare calendar-year medians. Monthly medians move around within each year, so they are not used for headline growth rates.
- Postcode changes compare 2024 with 2025 for each postcode, dwelling type and bedroom count. Very small groups are excluded.

## Pipeline

```
data/raw/*.xlsx ──► src/load.py ──► data/processed/lodgements.parquet
                                            │
                                            ▼
                    src/build_db.py ──► data/rentals.db (SQLite)
                                            │
                                            ▼
                    src/run_queries.py ──► outputs/*.csv (results tables)

tableau_data/*.csv (cleaned data prepared for Tableau) ──► sydney_rentals.twb
```

Cleaning rules (`src/load.py`): the header row is detected automatically (the files have a legend block above the data); dwelling codes are decoded; rows without a date, postcode or rent are dropped; postcodes outside 2000–2999 are dropped; weekly rents outside $50–$10,000 are treated as entry errors; identical rows are kept, because the data has no tenancy ID and they are usually separate leases (for example, two units in one building let on the same day at the same rent).

![Monthly median rent](outputs/monthly_median_rent.png)

## How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# download the 2023–2025 rental bond lodgement .xlsx files from NSW Fair Trading into data/raw/
python src/load.py
python src/build_db.py
python src/run_queries.py
python src/charts.py
```

Open `sydney_rentals.twb` in Tableau Public to edit the dashboard; it reads the files in `tableau_data/`.

## Next steps

- **Stage 2:** predict weekly rent from postcode, dwelling type, bedrooms and date; compare a linear baseline with LightGBM; explain the drivers with SHAP.
- **Stage 3:** answer plain-English questions with an LLM that writes SQL against `rentals.db`, scored on a 50-question test set.
