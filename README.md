# F1 Data Lab

**F1 Data Lab** is an independent, beginner-friendly open-source project for exploring Formula 1 session data. It provides an interactive dashboard for comparing driver lap times and viewing pace trends.

> **Project status:** early prototype. The bundled demo dataset is synthetic and illustrative; it is not official race timing data.

## Features

- Offline demo mode using the bundled sample dataset.
- Optional session loading through the [FastF1](https://github.com/theOehrly/Fast-F1) Python package.
- Season-aware Grand Prix selection from the FastF1 event schedule.
- Driver selection, lap-time progression, and average pace comparison.
- Download filtered lap data as CSV.
- Automated tests for demo data integrity and FastF1 lap-data normalization.

## Run locally

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/gororongyena/f1-data-lab.git
cd f1-data-lab
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Choose **Demo dataset** to explore the included illustrative data without an internet connection.

## Run tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions runs the test suite on pushes and pull requests targeting `main`.

## Deploy with Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub.
2. Create an app and select `gororongyena/f1-data-lab`, branch `main`, and file path `app.py`.
3. Deploy. The app installs packages from `requirements.txt`.

The demo mode is the recommended first check after deployment. FastF1 mode needs outbound internet access and may take longer on the first data load.

## Verify live FastF1 connectivity

The standard test suite uses controlled sample inputs and does not contact FastF1. To verify that the upstream event schedule, session download, and lap-data normalization work together, run:

```bash
python scripts/smoke_fastf1.py
```

GitHub Actions also runs this live smoke test when its script, workflow, data-normalization module, or runtime dependencies change. It loads the final 2025 race weekend, so the check uses a completed session rather than a future event.

## Use real session data

Choose **FastF1 session data** in the sidebar, select a season, choose a Grand Prix from the FastF1 event schedule, and select a session. The event list is retrieved online; the first session-data download may take several minutes. FastF1 availability and upstream data access can change; consult the [FastF1 documentation](https://docs.fastf1.dev/) if a session cannot be loaded.

## Data and attribution

- `data/demo_laps.csv` contains synthetic illustrative data created for this project. It must not be cited as official timing data.
- Real session data is retrieved at runtime using FastF1. Review FastF1's documentation and terms before redistributing data.
- This project is unofficial and is not affiliated with Formula 1, FIA, or any team.

## Roadmap

- [x] Add a season-aware Grand Prix schedule browser powered by FastF1.
- [x] Normalize FastF1 lap data into a stable dashboard schema.
- [x] Add automated tests for demo data integrity and FastF1 lap normalization.
- [ ] Add qualifying and race pace comparison modes.
- [ ] Add tyre-stint visualization.
- [ ] Add pit-stop and safety-car context where reliable data is available.
- [ ] Add Korean and English interface support.

## Contributing

Issues, bug reports, documentation improvements, and code contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Use the issue templates when reporting a bug or proposing a feature. The project is an early prototype, so please include reproducible details and avoid treating synthetic demo values as official timing data.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
