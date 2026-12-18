from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_renders_in_demo_mode():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    assert not app.exception
    assert app.title[0].value == "🏎️ F1 Data Lab"
    assert len(app.metric) == 3
