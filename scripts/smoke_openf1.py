"""Live OpenF1 smoke test against a completed 2025 race session."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from f1_data import load_openf1_schedule, load_openf1_session


def main() -> None:
    schedule = load_openf1_schedule(2025)
    races = schedule[schedule["session_name"].astype(str).str.lower() == "race"]
    if races.empty:
        raise RuntimeError("OpenF1 returned no 2025 race sessions.")

    race = races.sort_values("date_start").iloc[-1]
    laps = load_openf1_session(int(race["session_key"]))
    if laps.empty:
        raise RuntimeError(f"No valid lap data returned for {race['meeting_name']}.")

    print(
        "OpenF1 live API smoke test passed: "
        f"2025 {race['meeting_name']} Race, {len(laps)} valid laps, "
        f"{laps['Driver'].nunique()} drivers."
    )


if __name__ == "__main__":
    main()
