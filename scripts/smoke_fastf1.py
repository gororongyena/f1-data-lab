"""Live FastF1 smoke test against the latest completed 2025 race weekend."""

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import fastf1

from f1_data import normalize_fastf1_laps


def main() -> None:
    cache_dir = Path(tempfile.gettempdir()) / "f1-data-lab-fastf1-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    fastf1.Cache.enable_cache(str(cache_dir))

    schedule = fastf1.get_event_schedule(2025, include_testing=False)
    if schedule.empty:
        raise RuntimeError("FastF1 returned an empty 2025 event schedule.")

    event = schedule.iloc[-1]
    round_number = int(event["RoundNumber"])
    event_name = str(event["EventName"])

    session = fastf1.get_session(2025, round_number, "R")
    session.load(laps=True, telemetry=False, weather=False, messages=False)

    normalized = normalize_fastf1_laps(session.laps.copy())
    if normalized.empty:
        raise RuntimeError(f"No valid lap data returned for {event_name} (2025 race).")

    drivers = normalized["Driver"].nunique()
    print(
        "FastF1 live smoke test passed: "
        f"2025 {event_name} (R), {len(normalized)} valid laps, {drivers} drivers."
    )


if __name__ == "__main__":
    main()
