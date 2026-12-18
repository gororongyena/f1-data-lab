# F1 Data Lab

**F1 Data Lab** is an independent, beginner-friendly open-source project for exploring Formula 1 session data. It provides an interactive dashboard for comparing driver lap times and viewing pace trends.

> **Project status:** early prototype. The bundled demo dataset is synthetic and illustrative; it is not official race timing data.

## Features

- Offline demo mode using the bundled sample dataset.
- Historical F1 session data through the [OpenF1 API](https://openf1.org/), with no API key required.
- Season-aware Grand Prix and session selection.
- Driver selection, lap-time progression, and average pace comparison.
- Tyre compound and stint context where supplied by the API.
- Download filtered lap data as CSV.
- Automated tests for demo data, OpenF1 normalization, and dashboard rendering.
- A live API smoke test that checks a completed race session.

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

Choose **Demo dataset** to explore the included illustrative data without an internet connection. Choose **OpenF1 historical data** to browse completed sessions.

## Run tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions runs the test suite on pushes and pull requests targeting `main`.

## Verify live OpenF1 connectivity

The integration smoke test retrieves the 2025 session schedule, downloads lap, driver, and tyre-stint records for the latest completed 2025 race, and checks that valid rows are available.

```bash
python scripts/smoke_openf1.py
```

GitHub Actions runs this check when its script, workflow, data module, or runtime dependencies change. OpenF1's free historical API is limited to 3 requests per second and 30 requests per minute; the app caches schedule and session responses to avoid unnecessary requests.

## Live demo

Try the deployed dashboard: **[F1 Data Lab](https://f1-data-lab-gororong.streamlit.app/)**.

The app is hosted on Streamlit Community Cloud. Select Demo dataset for an offline-style walkthrough, or OpenF1 historical data to load completed sessions (2023 onwards).

## Deploy with Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and authorize access to this public repository.
2. Create an app and select repository `gororongyena/f1-data-lab`, branch `main`, and entrypoint file `app.py`.
3. Deploy. The app installs packages from `requirements.txt`.

The demo mode is the recommended first check after deployment. OpenF1 mode requires an internet connection. Community Cloud deployment requires the repository owner to authorize Streamlit and create the app.

## Data and attribution

- Historical session data is retrieved at runtime from OpenF1. The free API provides historical data from 2023 onwards without authentication; real-time access is a separate paid service.
- OpenF1 is an independent, unofficial project and is not affiliated with Formula 1, FIA, or any F1 team. Its API is intended for educational, research, and non-commercial fan projects; review its current terms before using the data commercially.
- `data/demo_laps.csv` contains synthetic illustrative data created for this project. It must not be cited as official timing data.
- This project is unofficial and is not affiliated with Formula 1, FIA, or any team.

## Roadmap

- [x] Add a season-aware session browser powered by OpenF1.
- [x] Normalize lap, driver, and tyre-stint data into a stable dashboard schema.
- [x] Add automated tests for demo data, normalization, and dashboard rendering.
- [x] Add a live historical API smoke test.
- [ ] Add qualifying and race pace comparison modes.
- [ ] Add tyre-stint visualization.
- [ ] Add pit-stop and safety-car context where reliable data is available.
- [ ] Add Korean and English interface support.

## Contributing

Issues, bug reports, documentation improvements, and code contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Use the issue templates when reporting a bug or proposing a feature. The project is an early prototype, so please include reproducible details and avoid treating synthetic demo values as official timing data.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
