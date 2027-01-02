from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data" / "raw" / "cars_trimmed.csv"
DB_PATH = ROOT / "data" / "saaf_gaari.db"
OUT_CSV = ROOT / "data" / "processed" / "model_ready_cars.csv"
SCHEMA_SQL = ROOT / "sql" / "01_schema_and_load.sql"
FEATURES_SQL = ROOT / "sql" / "02_feature_engineering.sql"


def main() -> None:
    df = pd.read_csv(RAW_CSV)

    # Normalize column names in case Excel changed casing or added spaces
    df.columns = [c.strip().lower() for c in df.columns]

    # Basic cleaning & leakage safety
    df = df.drop_duplicates(subset=["listing_id"]).copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["mileage_km"] = pd.to_numeric(df["mileage_km"], errors="coerce")
    df["engine_cc"] = pd.to_numeric(df["engine_cc"], errors="coerce")
    df["price_pkr"] = pd.to_numeric(df["price_pkr"], errors="coerce")

    df["brand"] = df["brand"].fillna("Unknown").astype(str).str.strip()
    df["model"] = df["model"].fillna("Unknown").astype(str).str.strip()
    df["variant"] = df["variant"].fillna("Standard").astype(str).str.strip()
    df["fuel_type"] = df["fuel_type"].fillna("Unknown").astype(str).str.strip()
    df["transmission"] = df["transmission"].fillna("Unknown").astype(str).str.strip()
    df["city"] = df["city"].fillna("Unknown").astype(str).str.strip()

    df = df.dropna(subset=["listing_id", "year", "mileage_km", "price_pkr"])
    df = df[(df["price_pkr"] > 0) & (df["mileage_km"] >= 0)]
    df["engine_cc"] = df["engine_cc"].fillna(df["engine_cc"].median())

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))

        # Reset tables so re-running the pipeline stays clean and repeatable
        conn.executescript(
            """
            DELETE FROM listings;
            DELETE FROM cars;
            DELETE FROM locations;
            """
        )

        # 1. Locations
        cities = sorted(df["city"].unique())
        conn.executemany(
            "INSERT OR IGNORE INTO locations (city) VALUES (?)",
            [(c,) for c in cities],
        )
        loc_map = dict(conn.execute("SELECT city, location_id FROM locations").fetchall())

        # 2. Cars
        car_cols = ["brand", "model", "variant", "year", "fuel_type", "transmission", "engine_cc"]
        unique_cars = df[car_cols].drop_duplicates()
        conn.executemany(
            """
            INSERT OR IGNORE INTO cars
                (brand, model, variant, year, fuel_type, transmission, engine_cc)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            list(unique_cars.itertuples(index=False, name=None)),
        )
        car_rows = conn.execute(
            """
            SELECT car_id, brand, model, variant, year, fuel_type, transmission, engine_cc
            FROM cars
            """
        ).fetchall()
        car_map = {
            (
                str(brand),
                str(model),
                str(variant),
                int(year),
                str(fuel_type),
                str(transmission),
                float(engine_cc),
            ): car_id
            for car_id, brand, model, variant, year, fuel_type, transmission, engine_cc in car_rows
        }

        # 3. Listings
        listing_records = []
        for row in df.itertuples(index=False):
            car_key = (
                row.brand,
                row.model,
                row.variant,
                int(row.year),
                row.fuel_type,
                row.transmission,
                float(row.engine_cc),
            )
            listing_records.append(
                (
                    int(row.listing_id),
                    car_map[car_key],
                    loc_map[row.city],
                    float(row.mileage_km),
                    float(row.price_pkr),
                )
            )
        conn.executemany(
            """
            INSERT OR REPLACE INTO listings
                (listing_id, car_id, location_id, mileage_km, price_pkr)
            VALUES (?, ?, ?, ?, ?)
            """,
            listing_records,
        )
        conn.commit()

        # Run SQL feature engineering query
        model_df = pd.read_sql_query(FEATURES_SQL.read_text(encoding="utf-8"), conn)
    finally:
        conn.close()

    # Additional pandas features (non-leaking)
    current_year = 2026
    model_df["car_age"] = (current_year - model_df["year"]).clip(lower=0)
    model_df["km_per_year"] = model_df["mileage_km"] / model_df["car_age"].clip(lower=1)
    model_df["mileage_vs_brand_avg"] = model_df["mileage_km"] - model_df["brand_avg_mileage_km"]
    model_df["is_automatic"] = (
        model_df["transmission"].str.lower().str.contains("auto", na=False).astype(int)
    )

    model_df = model_df.drop_duplicates(subset=["listing_id"]).dropna()
    model_df.to_csv(OUT_CSV, index=False)
    print(f"Saved {len(model_df)} rows to {OUT_CSV}")


if __name__ == "__main__":
    main()