# Saaf Gaari Motors — Used Car Price Prediction Pipeline

## Business Question
Given a used car's specifications, age, mileage, and listing context, what is a fair asking price range in PKR? Predicting a fair market price helps sellers avoid overpricing (which leaves good cars unsold for weeks) or underpricing their vehicles.

- **Target Column:** `price_pkr` (asking price in PKR)
- **Users:** Saaf Gaari Motors marketplace sellers and platform team (for pre-listing price guidance)

## Dataset & License
- **Dataset:** Pakistan Used Cars Dataset (PakWheels-derived listings; original content belongs to PakWheels and its users)
- **Source Link:** `[INSERT DATASET URL]`
- **Data Terms:** Research and educational use only; asking prices only (not final sale prices), with missing values in fields such as `variant` and `engine_cc`. Raw and processed data files are excluded from Git via `.gitignore`.
- **Code License:** MIT License (`LICENSE`) — applies to repository code only.

## Repository Structure
- `sql/01_schema_and_load.sql` — 3-table SQLite schema (`cars`, `sellers`, `sales`)
- `sql/02_feature_engineering.sql` — Feature engineering including SQL window functions
- `src/build_dataset.py` — Cleaning, SQLite ingestion, and CSV export script
- `tests/test_data_pipeline.py` — `pytest` validation checks (missing values, duplicates, ranges, row count)
- `.gitignore` — Excludes `.venv/`, `data/`, `.pytest_cache/`, and local artifacts
- `LICENSE` — MIT License (code only)

## Features & Leakage Check
- **Features:** Engineered features in SQL and Python, including SQL window functions.
- **Leakage Check:** Columns unavailable at or before listing/sale time are excluded from the model-ready output.

## Reproducing Locally (Optional)
Local SQLite/CSV artifacts are gitignored, so only run these if you are generating them on a fresh clone:

```powershell
pip install pandas pytest
python src/build_dataset.py
pytest -v