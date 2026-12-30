from pathlib import Path
import pandas as pd
import pytest

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "model_ready_cars.csv"


@pytest.fixture
def df() -> pd.DataFrame:
    assert DATA_PATH.exists(), f"Missing output file: {DATA_PATH}"
    return pd.read_csv(DATA_PATH)


def test_no_missing_values(df: pd.DataFrame) -> None:
    assert df.isna().sum().sum() == 0


def test_no_duplicates(df: pd.DataFrame) -> None:
    assert df["listing_id"].duplicated().sum() == 0


def test_valid_ranges(df: pd.DataFrame) -> None:
    assert (df["price_pkr"] > 0).all()
    assert (df["mileage_km"] >= 0).all()
    assert (df["car_age"] >= 0).all()


def test_minimum_row_count(df: pd.DataFrame) -> None:
    assert len(df) >= 3000