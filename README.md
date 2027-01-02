# Saaf Gaari Motors — Used Car Price Prediction Pipeline

## Business Questions
1. Given a used car's specifications, age, mileage, and listing context, what is a fair asking price range (`price_pkr`) for a vehicle on Saaf Gaari Motors?
2. How much do listing attributes—such as vehicle age, relative mileage within the same brand/year, transmission, and city—explain asking-price differences so sellers can price competitively without sitting unsold for weeks?

- **Target Column:** `price_pkr` (asking price in PKR)
- **Users:** Saaf Gaari Motors marketplace sellers and platform team (for pre-listing price guidance)

## Dataset & License
- **Dataset:** Pakistan Used Cars Dataset (PakWheels-derived listings; original content belongs to PakWheels and its users)
- **Source Link:** `[INSERT DATASET URL]`
- **Data Terms:** Research and educational use only; asking prices only (not final sale prices), with missing values in fields such as `variant` and `engine_cc`. Raw and processed data files are excluded from Git via `.gitignore`.
- **Code License:** MIT License (`LICENSE`) — applies to repository code only.

## Repository Structure
- `sql/01_schema_and_load.sql` — 3-table SQLite schema (`locations`, `cars`, `listings`)
- `sql/02_feature_engineering.sql` — Feature engineering including SQL window functions (`AVG() OVER`, `PERCENT_RANK() OVER`)
- `src/build_dataset.py` — Cleaning, SQLite ingestion, and CSV export script
- `tests/test_data_pipeline.py` — `pytest` validation checks on both SQLite (`data/saaf_gaari.db`) and the exported CSV
- `.gitignore` — Excludes `.venv/`, `data/`, `.pytest_cache/`, and local artifacts
- `LICENSE` — MIT License (code only)

## Features & Leakage Check
- **Features:** SQL window features (`brand_avg_mileage_km`, `mileage_pct_rank_in_year`) plus pandas features (`car_age`, `km_per_year`, `mileage_vs_brand_avg`, `is_automatic`).
- **Leakage Check:** Post-sale or final transaction columns are not present/excluded; only pre-listing attributes and `price_pkr` are retained.

## Reproducing Locally (Optional)
Local SQLite/CSV artifacts are gitignored, so only run these if you are generating them on a fresh clone:

```powershell
pip install pandas pytest
python src/build_dataset.py
pytest -v