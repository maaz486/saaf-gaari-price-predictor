from pathlib import Path
import sqlite3
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "saaf_gaari.db"
DATA_PATH = ROOT / "data" / "processed" / "model_ready_cars.csv"


@pytest.fixture
def db_conn() -> sqlite3.Connection:
    if not DB_PATH.exists():
        pytest.skip(f"Missing SQLite database: {DB_PATH}")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture
def df() -> pd.DataFrame:
    if not DATA_PATH.exists():
        pytest.skip(f"Missing output file: {DATA_PATH}")
    return pd.read_csv(DATA_PATH)


def test_sqlite_tables_and_row_counts(db_conn: sqlite3.Connection) -> None:
    counts = dict(
        db_conn.execute(
            """
            SELECT 'locations', COUNT(*) FROM locations
            UNION ALL
            SELECT 'cars', COUNT(*) FROM cars
            UNION ALL
            SELECT 'listings', COUNT(*) FROM listings
            """
        ).fetchall()
    )
    assert counts["locations"] > 0
    assert counts["cars"] > 0
    assert counts["listings"] >= 3000


def test_sqlite_foreign_keys_and_no_duplicates(db_conn: sqlite3.Connection) -> None:
    orphan_cars = db_conn.execute(
        "SELECT COUNT(*) FROM listings l LEFT JOIN cars c ON l.car_id = c.car_id WHERE c.car_id IS NULL"
    ).fetchone()[0]
    orphan_locs = db_conn.execute(
        "SELECT COUNT(*) FROM listings l LEFT JOIN locations loc ON l.location_id = loc.location_id WHERE loc.location_id IS NULL"
    ).fetchone()[0]
    dup_listings = db_conn.execute(
        "SELECT COUNT(*) FROM (SELECT listing_id FROM listings GROUP BY listing_id HAVING COUNT(*) > 1)"
    ).fetchone()[0]

    assert orphan_cars == 0
    assert orphan_locs == 0
    assert dup_listings == 0


def test_no_missing_values(df: pd.DataFrame) -> None:
    assert df.isna().sum().sum() == 0


def test_valid_ranges(df: pd.DataFrame) -> None:
    assert (df["price_pkr"] > 0).all()
    assert (df["mileage_km"] >= 0).all()
    assert (df["car_age"] >= 0).all()
    assert len(df) >= 3000