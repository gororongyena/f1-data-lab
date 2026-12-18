"""Data normalization helpers for F1 Data Lab."""

import pandas as pd


def normalize_fastf1_laps(laps: pd.DataFrame) -> pd.DataFrame:
    """Convert FastF1 lap objects into the app's stable, display-ready schema.

    Invalid or incomplete lap-time rows are excluded. The input DataFrame is
    never modified.
    """
    required = {"Driver", "LapNumber", "LapTime", "Compound", "Stint", "IsPersonalBest"}
    missing = required.difference(laps.columns)
    if missing:
        raise ValueError(f"FastF1 lap data is missing required columns: {', '.join(sorted(missing))}")

    result = pd.DataFrame(
        {
            "Driver": laps["Driver"].astype("string").str.strip(),
            "LapNumber": pd.to_numeric(laps["LapNumber"], errors="coerce"),
            "LapTimeSeconds": pd.to_timedelta(laps["LapTime"], errors="coerce").dt.total_seconds(),
            "Compound": laps["Compound"].fillna("Unknown").astype("string"),
            "Stint": pd.to_numeric(laps["Stint"], errors="coerce"),
            "IsPersonalBest": laps["IsPersonalBest"].fillna(False).astype(bool),
        }
    )

    result = result.dropna(subset=["Driver", "LapNumber", "LapTimeSeconds"])
    result = result[
        result["Driver"].ne("")
        & result["LapTimeSeconds"].gt(0)
        & result["LapNumber"].gt(0)
    ].copy()
    result["LapNumber"] = result["LapNumber"].astype(int)
    result["Stint"] = result["Stint"].astype("Int64")
    return result.reset_index(drop=True)
