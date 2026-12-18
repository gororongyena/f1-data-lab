import pandas as pd
import pytest

from f1_data import normalize_fastf1_laps


def sample_laps():
    return pd.DataFrame(
        {
            "Driver": ["VER", "HAM", "NOR", "   "],
            "LapNumber": [1, 2, 3, 4],
            "LapTime": pd.to_timedelta(
                ["0 days 00:01:30.500", "0 days 00:01:31.250", "NaT", "0 days 00:01:32.000"]
            ),
            "Compound": ["SOFT", None, "MEDIUM", "HARD"],
            "Stint": [1, 1, 2, 1],
            "IsPersonalBest": [True, False, None, False],
        }
    )


def test_normalizer_returns_stable_columns_and_seconds():
    result = normalize_fastf1_laps(sample_laps())
    assert result.columns.tolist() == [
        "Driver", "LapNumber", "LapTimeSeconds", "Compound", "Stint", "IsPersonalBest"
    ]
    assert result["Driver"].tolist() == ["VER", "HAM"]
    assert result["LapTimeSeconds"].tolist() == [90.5, 91.25]


def test_normalizer_fills_missing_compound_and_personal_best():
    result = normalize_fastf1_laps(sample_laps())
    assert result.loc[1, "Compound"] == "Unknown"
    assert result["IsPersonalBest"].tolist() == [True, False]


def test_normalizer_does_not_mutate_input():
    source = sample_laps()
    before = source.copy(deep=True)
    normalize_fastf1_laps(source)
    pd.testing.assert_frame_equal(source, before)


def test_normalizer_rejects_missing_required_columns():
    with pytest.raises(ValueError, match="missing required columns"):
        normalize_fastf1_laps(pd.DataFrame({"Driver": ["VER"]}))


def test_normalizer_returns_empty_frame_when_no_valid_laps_exist():
    source = sample_laps().iloc[[2, 3]].copy()
    result = normalize_fastf1_laps(source)
    assert result.empty
    assert "LapTimeSeconds" in result.columns
