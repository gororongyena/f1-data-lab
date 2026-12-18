from pathlib import Path
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from f1_data import load_openf1_schedule, load_openf1_session

st.set_page_config(page_title="F1 Data Lab", page_icon="🏎️", layout="wide")
ROOT = Path(__file__).parent
DEMO_FILE = ROOT / "data" / "demo_laps.csv"

st.title("🏎️ F1 Data Lab")
st.caption("Explore Formula 1 session data, compare driver pace, and inspect lap-time trends.")


@st.cache_data(show_spinner=False)
def load_demo() -> pd.DataFrame:
    """Load the bundled synthetic sample dataset."""
    return pd.read_csv(DEMO_FILE)


@st.cache_data(show_spinner=True, ttl=86400)
def cached_openf1_schedule(year: int) -> pd.DataFrame:
    """Load historical session metadata from OpenF1."""
    return load_openf1_schedule(year)


@st.cache_data(show_spinner=True, ttl=3600)
def cached_openf1_laps(session_key: int) -> pd.DataFrame:
    """Load and normalize a historical OpenF1 session."""
    return load_openf1_session(session_key)


with st.sidebar:
    st.header("Data source")
    source = st.radio("Choose data", ["Demo dataset", "OpenF1 historical data"])
    if source == "OpenF1 historical data":
        year = st.number_input(
            "Season", min_value=2023, max_value=2035, value=datetime.now().year, step=1
        )
        try:
            schedule = cached_openf1_schedule(int(year))
        except Exception as exc:
            st.error(f"Could not load the OpenF1 session schedule: {exc}")
            st.stop()

        if schedule.empty:
            st.warning("No historical sessions were found for this season. OpenF1 currently provides historical data from 2023 onwards.")
            st.stop()

        meetings = (
            schedule[["meeting_key", "meeting_name"]]
            .drop_duplicates()
            .sort_values("meeting_name")
        )
        meeting_name = st.selectbox("Grand Prix", meetings["meeting_name"].tolist())
        meeting_sessions = schedule[schedule["meeting_name"] == meeting_name].copy()
        meeting_sessions = meeting_sessions.sort_values("date_start")
        session_labels = meeting_sessions["session_name"].astype(str).tolist()
        session_name = st.selectbox("Session", session_labels)
        selected_session = meeting_sessions[
            meeting_sessions["session_name"].astype(str) == session_name
        ].iloc[0]
        session_key = int(selected_session["session_key"])
        st.caption("Historical data from 2023 onwards. Live timing is not included in the free OpenF1 API.")
    else:
        st.caption("The bundled sample data works without an internet connection.")


try:
    if source == "Demo dataset":
        laps_df = load_demo()
        session_label = "Demo session · illustrative sample data"
    else:
        laps_df = cached_openf1_laps(session_key)
        session_label = f"{year} {meeting_name} · {session_name}"
except Exception as exc:
    st.error(f"Could not load the selected session: {exc}")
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
selected = st.multiselect("Drivers to compare", drivers, default=drivers[: min(4, len(drivers))])
view = valid[valid["Driver"].isin(selected)] if selected else valid.iloc[0:0]
left, right = st.columns(2)

with left:
    st.markdown("#### Lap-time progression")
    if not view.empty:
        fig = px.line(
            view, x="LapNumber", y="LapTimeSeconds", color="Driver", markers=True,
            labels={"LapNumber": "Lap", "LapTimeSeconds": "Lap time (s)"},
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one driver to display the chart.")

with right:
    st.markdown("#### Average lap time by driver")
    if not view.empty:
        pace = view.groupby("Driver", as_index=False)["LapTimeSeconds"].mean().sort_values("LapTimeSeconds")
        fig = px.bar(
            pace, x="Driver", y="LapTimeSeconds", color="Driver",
            labels={"LapTimeSeconds": "Average lap time (s)"},
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one driver to display the chart.")

st.markdown("#### Lap data")
st.dataframe(view.sort_values(["Driver", "LapNumber"]), use_container_width=True, hide_index=True)
csv = view.to_csv(index=False).encode("utf-8")
st.download_button("Download selected laps as CSV", data=csv, file_name="f1_data_lab_laps.csv", mime="text/csv")
st.divider()
if source == "OpenF1 historical data":
    st.caption("Historical session data provided by OpenF1 · https://openf1.org/")
else:
    st.caption("Demo values are synthetic and illustrative, not official timing data.")
st.caption("F1 Data Lab is an independent fan-made project and is not affiliated with Formula 1, FIA, or any F1 team.")
