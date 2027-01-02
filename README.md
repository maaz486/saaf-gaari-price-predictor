# Saaf Gaari Price Predictor

A reproducible SQL-and-Python data pipeline that ingests, normalizes, engineers features for, and validates Pakistani used car listings to prepare a model-ready dataset for price prediction.

## Business Problem & Target Users
* **Business Questions:**
  1. Which vehicle attributes (age, mileage, brand, transmission, fuel type, and city) have the strongest impact on used car asking prices in Pakistan?
  2. How do listing prices compare against brand-level mileage and age baselines to help spot underpriced or overpriced deals?
* **Target Column:** `price_pkr` (continuous regression target, excluded from input features).
* **Target Users:** Used car buyers, individual sellers, local dealerships, and pricing analysts looking for transparent, data-backed market estimates before a sale closes.

## Dataset & Licensing
- **Source:** Pakistan Used Cars Dataset: Prices & Specs 2026 (`danishjmeo`)
- **URL:** https://www.kaggle.com/datasets/danishjmeo/pakistan-used-cars-dataset-prices-and-specs-2026
- **Scope:** 10,000+ used car listings (year, mileage, fuel, transmission, city, price)
- **License:** Other (specified in description)
  - **Source & ownership:** Collected from publicly visible PakWheels listings; the original content belongs to PakWheels and its users.
  - **Permitted use:** Shared for research and educational use only.
  - **Privacy:** Contains no seller names, phone numbers, or photos.
  - **Takedown contact:** Rights holders who want anything changed or removed are asked to contact the dataset author (Danish Javaid Meo).
- **Redistribution note:** Because of these terms, raw and processed data files inside `data/` are excluded from version control via `.gitignore` and must be downloaded directly from Kaggle. Repository **code** is licensed separately under the MIT License (see `LICENSE`).

## Leakage Check (Pre-Sale Availability)
- **Target:** `price_pkr` (used only as the prediction target, never as an input feature).
- **Not available before the sale (post-sale / transaction columns to exclude):**
  - **Settlement & deal terms:** `final_sale_price_pkr`, `negotiated_discount_pkr`, `sale_date`, `transaction_id`, `payment_status`, `escrow_status`
  - **Post-transfer & ownership changes:** `buyer_id`, `new_owner_city`, `transfer_fee_paid`, `registration_transfer_date`, `post_sale_inspection_score`, `warranty_claim_count`, `return_or_refund_flag`
  - **Post-close outcomes (if present):** `days_to_sell`, `price_residual`, `overpriced_flag`
- **Feature engineering guardrail:** Only pre-sale listing attributes and non-leaking derived features (such as `car_age`, `km_per_year`, and `brand_avg_mileage_km`) are kept for modeling. Any cross-row aggregates used during training should be fit strictly inside training/CV folds.

## Project Structure
```text
saaf-gaari-price-predictor/
├── data/                         # Git-ignored raw CSVs, SQLite DB, and processed CSV output
├── sql/
│   ├── 01_schema_and_load.sql    # Normalized SQLite schema & staging load
│   └── 02_feature_engineering.sql# Feature transformations & model-ready view
├── src/
│   └── build_dataset.py          # Python ETL runner with normalized car_map key lookups
├── tests/
│   └── test_data_pipeline.py     # pytest suite verifying tables, FKs, nulls, and ranges
├── .gitignore
├── LICENSE
└── README.md