# 🌍 WORLDGUARD — Global Food Vulnerability Intelligence

**See the signal. Understand the cause.**

**Live demo:** [WORLDGUARD](https://worldguard-intelligence.streamlit.app/) — deployment and all eight original screen loads and the new Evidence Lab verified on 25 December 2026.

A premium, interactive, explainable Streamlit **Build-track prototype** for exploring how food-price, economic, agricultural and production-stress signals could be combined in a transparent screening workflow.

> [!IMPORTANT]
> **The bundled country and Indian-state scores are synthetic demonstrations.** They are **not** observed real-world measurements, live food-security alerts, validated forecasts, or official classifications. The model weights and bands are unvalidated prototype choices. Published World Bank macroeconomic context can be retrieved separately and is **not** blended into the demo GFVS.

## Features

| Screen | What works |
| --- | --- |
| Command Center | Synthetic country count, score cards, world map, review signals |
| Global Risk Map | Region/band filters, interactive map, results table |
| Country Intelligence | Country selection, component breakdown and contribution analysis; synthetic trend visibly labeled |
| India Radar | State points on a geographic chart, state comparison and drivers |
| Crisis Simulator | Interactive sliders changing component scores, immediate recalculation and comparison |
| Early Warnings | Adjustable thresholds and explainable flags with CSV export |
| Evidence Lab | Four published FAO/WDI food indicators, historical curves with explicit gaps, same-year comparison, source links and evidence CSV |
| Data Explorer | Demo data inspection/CSV export + optional real World Bank published context |
| Methodology | Formula, coverage rules, source links, limitations and architecture |

## Start locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed in the console, usually `http://localhost:8501`.

## Run tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
# Evidence Lab offline checks (standard library)
python -m unittest discover -s tests -p test_evidence.py -v
```

## Deploy on Streamlit Community Cloud

1. Push this project into a **fresh repository** in your own GitHub account. Competition repo: `LogicLoopSona/worldguard-food-intelligence`.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/) and sign in using GitHub.
3. Click **Create app** → **I have an app** (wording may vary).
4. Choose repository `LogicLoopSona/worldguard-food-intelligence`, branch `main`, and entrypoint **`app.py`**.
5. Choose an app address if available and click **Deploy**. Copy the *actual* `https://...streamlit.app` URL from your dashboard; it cannot be inferred in advance.
6. Open the public app in an incognito browser, test all 9 pages, check deployment logs for errors, and keep it available through the competition's required period.

Official instructions: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Scoring model (prototype only)

`GFVS = 0.30 × P + 0.25 × E + 0.25 × A + 0.20 × F`

- `P`: normalized food-price pressure; `E`: economic vulnerability;
- `A`: agricultural/climate stress; `F`: production stress.
- Four **synthetic** components already scaled between 0 and 100 in the bundled CSV.
- If 3 components are available, the prototype renormalizes the remaining weights (published rule).
- If fewer than 3 components are available, **do not show a GFVS**. Missing does not mean zero.
- The 0–24 / 25–49 / 50–74 / 75–100 bands are illustration only.

**Before real deployment:** identify specific indicators, reconcile definitions and reporting periods, normalize documented raw data, retain provenance, consult experts, and back-test against independent historical food-security outcomes. Don't allocate resources automatically from the prototype score.

## Data lineage

- `data/demo_countries.csv` — 25 entirely synthetic country observations (made up for an interface demo).
- `data/demo_india.csv` — 12 entirely synthetic state examples, located by **approximate state capital coordinates**, not polygons.
- `worldguard/worldbank.py` — optional calls to the documented [World Bank Indicators API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries), for general CPI inflation and GDP per capita. Values are labeled with source and *published year*. **CPI here is not a food-price indicator.**
- `worldguard/evidence.py` — separately retrieves published FAO/WDI annual food production index, cereal yield, undernourishment and moderate/severe food insecurity. Each observation is tied to its indicator, year, unit and source. No value is imputed or blended into GFVS.
- Synthetic bundled scores must not be interpreted as measured food insecurity. Evidence Lab displays published estimates instead.

## Project layout

```text
app.py                        # Streamlit UI and interactions
worldguard/scoring.py         # explainable weighted GFVS + coverage rule
worldguard/scenarios.py       # scenario score-point changes
worldguard/alerts.py          # deterministic alert rules
worldguard/data.py            # synthetic data loaders + synthetic trend
worldguard/worldbank.py       # optional external source with provenance
worldguard/evidence.py        # annual FAO/WDI observations, partial failures and comparable years
worldguard/__init__.py
data/demo_countries.csv
data/demo_india.csv
.streamlit/config.toml        # dark theme
requirements.txt
requirements-dev.txt
tests/                          # unit tests
WALKTHROUGH.md                 # walkthrough questions and AI disclosure
```

## Competition compliance and AI disclosure

This application was developed with **ChatGPT AI assistance** and reviewed through unit tests. AI-assisted code must be understood and verified by the submitting participant. Keep genuine GitHub commit history; do not misrepresent code authorship, test results, live deployment status or data accuracy. Do **not** reuse a copied submission or suggest work was done by a human when it was AI-generated.

Official competition: https://acciojob.com/aiopen/rules — check the assigned *specific build brief* and all mandatory features; this application is a concept prototype, **not proof** that the competition's problem-specific rubric is fulfilled.
