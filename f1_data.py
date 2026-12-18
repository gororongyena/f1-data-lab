"""OpenF1 API access and normalization for F1 Data Lab."""

import time
from typing import Any

import pandas as pd
import requests

API_BASE = "https://api.openf1.org/v1"


def _fetch(endpoint: str, params: dict[str, Any]) -> pd.DataFrame:
    """Fetch one OpenF1 endpoint with conservative pacing for the free tier."""
    time.sleep(0.4)
    response = requests.get(f"{API_BASE}/{endpoint}", params=params, timeout=30)
    if response.status_code == 429:
        raise RuntimeError("OpenF1 rate limit reached. Please wait a minute and try again.")
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError(f"Unexpected response from OpenF1 endpoint: {endpoint}")
    return pd.DataFrame(payload)


def load_openf1_schedule(year: int) -> pd.DataFrame:
    """Return session metadata enriched with Grand Prix names."""
    schedule = _fetch("sessions", {"year": int(year)})
    if schedule.empty:
        return schedule

    required = {"session_key", "meeting_key", "session_name", "date_start"}
    missing = required.difference(schedule.columns)
    if missing:
        raise ValueError(f"OpenF1 session data is missing columns: {', '.join(sorted(missing))}")

    meetings = _fetch("meetings", {"year": int(year)})
    if meetings.empty or not {"meeting_key", "meeting_name"}.issubset(meetings.columns):
        raise ValueError("OpenF1 did not return Grand Prix names for this season.")

    meeting_names = meetings[["meeting_key", "meeting_name"]].drop_duplicates("meeting_key")
    schedule = schedule.merge(meeting_names, on="meeting_key", how="left")
    schedule["date_start"] = pd.to_datetime(schedule["date_start"], errors="coerce", utc=True)
    return schedule.dropna(
        subset=["session_key", "meeting_key", "meeting_name", "session_name"]
    ).sort_values(["date_start", "session_name"]).reset_index(drop=True)


def normalize_openf1_laps(
    laps: pd.DataFrame,
    drivers: pd.DataFrame | None = None,
    stints: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Convert OpenF1 lap, driver, and stint data into the dashboard schema."""
    required = {"driver_number", "lap_number", "lap_duration"}
    missing = required.difference(laps.columns)
    if missing:
        raise ValueError(f"OpenF1 lap data is missing columns: {', '.join(sorted(missing))}")

    result = pd.DataFrame({
        "DriverNumber": pd.to_numeric(laps["driver_number"], errors="coerce"),
        "LapNumber": pd.to_numeric(laps["lap_number"], errors="coerce"),
        "LapTimeSeconds": pd.to_numeric(laps["lap_duration"], errors="coerce"),
        "Compound": "Unknown",
        "Stint": pd.Series(pd.NA, index=laps.index, dtype="Int64"),
    }, index=laps.index)

    result = result.dropna(subset=["DriverNumber", "LapNumber", "LapTimeSeconds"])
    result = result[
        result["DriverNumber"].gt(0)
        & result["LapNumber"].gt(0)
        & result["LapTimeSeconds"].gt(0)
    ].copy()

    if drivers is not None and not drivers.empty and {"driver_number", "name_acronym"}.issubset(drivers.columns):
        driver_map = drivers.drop_duplicates("driver_number").set_index("driver_number")["name_acronym"]
        result["Driver"] = result["DriverNumber"].map(driver_map)
    else:
        result["Driver"] = pd.NA

    result["Driver"] = result["Driver"].fillna(result["DriverNumber"].astype(int).astype(str)).astype("string")

    if stints is not None and not stints.empty:
        stint_columns = {"driver_number", "lap_start", "lap_end", "stint_number", "compound"}
        if stint_columns.issubset(stints.columns):
            for stint in stints.itertuples(index=False):
                mask = (
                    result["DriverNumber"].eq(getattr(stint, "driver_number"))
                    & result["LapNumber"].between(getattr(stint, "lap_start"), getattr(stint, "lap_end"))
                )
                result.loc[mask, "Compound"] = getattr(stint, "compound") or "Unknown"
                result.loc[mask, "Stint"] = getattr(stint, "stint_number")

    result["LapNumber"] = result["LapNumber"].astype(int)
    result["Stint"] = result["Stint"].astype("Int64")
    result["IsPersonalBest"] = result["LapTimeSeconds"].eq(
        result.groupby("Driver")["LapTimeSeconds"].transform("min")
    )
    result["Compound"] = result["Compound"].fillna("Unknown").astype("string")
    return result[
        ["Driver", "LapNumber", "LapTimeSeconds", "Compound", "Stint", "IsPersonalBest"]
    ].sort_values(["Driver", "LapNumber"]).reset_index(drop=True)


def load_openf1_session(session_key: int) -> pd.DataFrame:
    """Download and normalize laps, driver names, and tyre stint metadata."""
    params = {"session_key": int(session_key)}
    laps = _fetch("laps", params)
    if laps.empty:
        return pd.DataFrame(columns=[
            "Driver", "LapNumber", "LapTimeSeconds", "Compound", "Stint", "IsPersonalBest"
        ])
    drivers = _fetch("drivers", params)
    stints = _fetch("stints", params)
    return normalize_openf1_laps(laps, drivers, stints)
