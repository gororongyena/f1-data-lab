from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="F1 Data Lab", page_icon="🏎️", layout="wide")

ROOT = Path(__file__).parent
DEMO_FILE = ROOT / "data" / "demo_laps.csv"

st.title("🏎️ F1 Data Lab")
st.caption(
    "Explore Formula 1 session data, compare driver pace, "
    "and inspect lap-time trends."
)


@st.cache_data(show_spinner=False)
def load_demo() -> pd.DataFrame:
    """Load the bundled synthetic sample dataset."""
    return pd.read_csv(DEMO_FILE)


@st.cache_data(show_spinner=True, ttl=86400)
def load_event_schedule(year: int) -> list[str]:
    """Return official event names available in the selected FastF1 season."""
    import fastf1

    schedule = fastf1.get_event_schedule(year, include_testing=False)
    return schedule["EventName"].dropna().astype(str).tolist()


@st.cache_data(show_spinner=True, ttl=3600)
def load_fastf1_session(
    year: int, event_name: str, session_code: str
) -> pd.DataFrame:
    """Load lap data for a session through FastF1."""
    import fastf1

    cache_dir = ROOT / ".fastf1_cache"
    cache_dir.mkdir(exist_ok=True)
    fastf1.Cache.enable_cache(str(cache_dir))

    session = fastf1.get_session(year, event_name, session_code)
    session.load(laps=True, telemetry=False, weather=False, messages=False)
    laps = session.laps.copy()

    result = pd.DataFrame(
        {
            "Driver": laps["Driver"],
            "LapNumber": laps["LapNumber"],
            "LapTimeSeconds": laps["LapTime"].dt.total_seconds(),
            "Compound": laps["Compound"].fillna("Unknown"),
            "Stint": laps["Stint"],
            "IsPersonalBest": laps["IsPersonalBest"],
        }
    )
    return result.dropna(subset=["LapTimeSeconds"])


with st.sidebar:
    st.header("Data source")
    source = st.radio("Choose data", ["Demo dataset", "FastF1 session data"])

    if source == "FastF1 session data":
        from datetime import datetime

        year = st.number_input(
            "Season",
            min_value=2018,
            max_value=2035,
            value=datetime.now().year,
            step=1,
        )
        try:
            event_names = load_event_schedule(int(year))
        except Exception as exc:
            st.error(
                "Could not load the event schedule. Check your internet connection "
                "and FastF1 availability."
            )
            st.exception(exc)
            st.stop()

        if not event_names:
            st.warning("No Grand Prix events were found for this season.")
            st.stop()

        event_name = st.selectbox("Grand Prix", event_names)
        session_code = st.selectbox(
            "Session", ["R", "Q", "SQ", "S", "FP1", "FP2", "FP3"]
        )
        st.caption(
            "The event list is loaded from FastF1. The first session-data load "
            "may take a few minutes and requires an internet connection."
        )
    else:
        st.caption("The bundled sample data works without an internet connection.")

try:
    if source == "Demo dataset":
        laps_df = load_demo()
        session_label = "Demo session · illustrative sample data"
    else:
        laps_df = load_fastf1_session(int(year), event_name, session_code)
        session_label = f"{year} {event_name} · {session_code}"
except Exception as exc:
    st.error(
        "Could not load the selected session. Check the event name, "
        "season, internet connection, and FastF1 availability."
    )
    st.exception(exc)
    st.stop()

if laps_df.empty:
    st.warning("No lap data was returned for this selection.")
    st.stop()

valid = laps_df.dropna(subset=["LapTimeSeconds"]).copy()
valid = valid[valid["LapTimeSeconds"] > 0]

if valid.empty:
    st.warning("There are no valid lap times to display.")
    st.stop()

st.subheader(session_label)

metric1, metric2, metric3 = st.columns(3)
metric1.metric("Drivers", valid["Driver"].nunique())
metric2.metric("Recorded laps", len(valid))
metric3.metric("Fastest lap", f"{valid['LapTimeSeconds'].min():.3f} s")

drivers = sorted(valid["Driver"].dropna().unique().tolist())
selected = st.multiselect(
    "Drivers to compare", drivers, default=drivers[: min(4, len(drivers))]
)
view = valid[valid["Driver"].isin(selected)] if selected else valid.iloc[0:0]

left, right = st.columns(2)

with left:
    st.markdown("#### Lap-time progression")
    if not view.empty:
        fig = px.line(
            view,
            x="LapNumber",
            y="LapTimeSeconds",
            color="Driver",
            markers=True,
            labels={"LapNumber": "Lap", "LapTimeSeconds": "Lap time (s)"},
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one driver to display the chart.")

with right:
    st.markdown("#### Average lap time by driver")
    if not view.empty:
        pace = (
            view.groupby("Driver", as_index=False)["LapTimeSeconds"]
            .mean()
            .sort_values("LapTimeSeconds")
        )
        fig = px.bar(
            pace,
            x="Driver",
            y="LapTimeSeconds",
            color="Driver",
            labels={"LapTimeSeconds": "Average lap time (s)"},
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one driver to display the chart.")

st.markdown("#### Lap data")
st.dataframe(
    view.sort_values(["Driver", "LapNumber"]),
    use_container_width=True,
    hide_index=True,
)

csv = view.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download selected laps as CSV",
    data=csv,
    file_name="f1_data_lab_laps.csv",
    mime="text/csv",
)

st.divider()
st.caption(
    "F1 Data Lab is an independent fan-made project and is not affiliated "
    "with Formula 1, FIA, or any F1 team."
)
