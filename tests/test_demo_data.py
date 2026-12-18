from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "demo_laps.csv"

EXPECTED_COLUMNS = {
    "Driver",
    "LapNumber",
    "LapTimeSeconds",
    "Compound",
    "Stint",
    "IsPersonalBest",
}


def load_demo_data() -> pd.DataFrame:
    return pd.read_csv(DATA_FILE)


def test_demo_dataset_has_expected_columns():
    data = load_demo_data()
    assert EXPECTED_COLUMNS.issubset(data.columns)


def test_demo_dataset_is_not_empty():
    data = load_demo_data()
    assert not data.empty


def test_demo_lap_times_are_positive_numbers():
    data = load_demo_data()
    assert pd.api.types.is_numeric_dtype(data["LapTimeSeconds"])
    assert data["LapTimeSeconds"].notna().all()
    assert (data["LapTimeSeconds"] > 0).all()


def test_each_driver_has_unique_lap_numbers():
    data = load_demo_data()
    assert not data.duplicated(subset=["Driver", "LapNumber"]).any()


def test_demo_dataset_has_driver_and_compound_values():
    data = load_demo_data()
    assert data["Driver"].notna().all()
    assert data["Compound"].notna().all()
    assert data["Driver"].nunique() >= 2


def test_lap_numbers_are_positive_integers():
    data = load_demo_data()
    assert pd.api.types.is_numeric_dtype(data["LapNumber"])
    assert data["LapNumber"].notna().all()
    assert (data["LapNumber"] > 0).all()
    assert (data["LapNumber"] % 1 == 0).all()


def test_stint_numbers_are_positive_integers():
    data = load_demo_data()
    assert pd.api.types.is_numeric_dtype(data["Stint"])
    assert data["Stint"].notna().all()
    assert (data["Stint"] > 0).all()
    assert (data["Stint"] % 1 == 0).all()


def test_personal_best_column_contains_boolean_values():
    data = load_demo_data()
    assert data["IsPersonalBest"].isin([True, False]).all()


def test_driver_and_compound_values_are_not_blank():
    data = load_demo_data()
    assert data["Driver"].astype(str).str.strip().ne("").all()
    assert data["Compound"].astype(str).str.strip().ne("").all()
