import pandas as pd
import pytest

import f1_data\nfrom f1_data import normalize_openf1_laps


def sample_data():
    laps = pd.DataFrame({
        "driver_number": [1, 1, 4, 4, 4],
        "lap_number": [1, 2, 1, 2, 3],
        "lap_duration": [91.2, 90.8, 92.1, None, 91.5],
    })
    drivers = pd.DataFrame({
        "driver_number": [1, 4],
        "name_acronym": ["VER", "NOR"],
    })
    stints = pd.DataFrame({
        "driver_number": [1, 4],
        "lap_start": [1, 1],
        "lap_end": [2, 3],
        "stint_number": [1, 2],
        "compound": ["MEDIUM", "SOFT"],
    })
    return laps, drivers, stints


def test_normalizer_maps_driver_names_and_lap_times():
    laps, drivers, stints = sample_data()
    result = normalize_openf1_laps(laps, drivers, stints)
    assert result["Driver"].tolist() == ["NOR", "NOR", "VER", "VER"]
    assert result["LapTimeSeconds"].tolist() == [92.1, 91.5, 91.2, 90.8]


def test_normalizer_maps_stints_and_compounds():
    laps, drivers, stints = sample_data()
    result = normalize_openf1_laps(laps, drivers, stints)
    assert result["Compound"].tolist() == ["SOFT", "SOFT", "MEDIUM", "MEDIUM"]
    assert result["Stint"].tolist() == [2, 2, 1, 1]


def test_normalizer_calculates_personal_best_per_driver():
    laps, drivers, stints = sample_data()
    result = normalize_openf1_laps(laps, drivers, stints)
    assert result["IsPersonalBest"].tolist() == [False, True, False, True]


def test_normalizer_does_not_mutate_input():
    laps, drivers, stints = sample_data()
    before = laps.copy(deep=True)
    normalize_openf1_laps(laps, drivers, stints)
    pd.testing.assert_frame_equal(laps, before)


def test_normalizer_rejects_missing_required_columns():
    with pytest.raises(ValueError, match="missing columns"):
        normalize_openf1_laps(pd.DataFrame({"driver_number": [1]}))


def test_normalizer_returns_empty_frame_when_no_valid_laps_exist():
    laps, drivers, stints = sample_data()
    result = normalize_openf1_laps(laps.iloc[[3]], drivers, stints)
    assert result.empty


def test_schedule_joins_grand_prix_names(monkeypatch):
    responses = [
        pd.DataFrame({
            "session_key": [9839],
            "meeting_key": [1276],
            "session_name": ["Race"],
            "date_start": ["2025-12-07T13:00:00+00:00"],
        }),
        pd.DataFrame({
            "meeting_key": [1276],
            "meeting_name": ["Abu Dhabi Grand Prix"],
        }),
    ]

    def fake_fetch(endpoint, params):
        return responses.pop(0)

    monkeypatch.setattr(f1_data, "_fetch", fake_fetch)
    schedule = f1_data.load_openf1_schedule(2025)

    assert schedule.loc[0, "meeting_name"] == "Abu Dhabi Grand Prix"
    assert schedule.loc[0, "session_name"] == "Race"
