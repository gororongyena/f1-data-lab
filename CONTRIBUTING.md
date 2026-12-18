# Contributing to F1 Data Lab

Thank you for considering a contribution. F1 Data Lab is an independent fan project and an early-stage open-source dashboard. Contributions of all sizes are welcome, including documentation, bug reports, tests, translations, and visualizations.

## Ways to contribute

- Report reproducible bugs using the bug report issue template.
- Suggest useful F1 data visualizations using the feature request template.
- Improve setup instructions, documentation, or translations.
- Add tests or improve data validation.
- Submit a focused code change.

## Before opening an issue

1. Search existing issues to avoid duplicates.
2. Include your operating system and Python version when relevant.
3. Include exact steps to reproduce the problem and expected versus actual behavior.
4. Remove personal information, API keys, tokens, and other secrets from logs.

## Development setup

Use Python 3.10 or newer:

```bash
git clone https://github.com/gororongyena/f1-data-lab.git
cd f1-data-lab
python -m venv .venv
pip install -r requirements-dev.txt
```

Run the automated test suite before submitting a change:

```bash
pytest -q
```

To launch the dashboard locally:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pull request process

1. For substantial changes, open an issue first so the scope can be discussed.
2. Create a focused branch and keep the change as small as practical.
3. Explain the user problem and the reason for the proposed change.
4. Run the tests and describe the validation performed in the pull request.
5. Link the related issue and add screenshots for UI changes where useful.

The pull request template lists the validation details expected from contributors.

## Data integrity

Do not present synthetic or illustrative values as official F1 timing data. Clearly label sample data, cite the relevant data source, and avoid claims that cannot be reproduced from the source data.
