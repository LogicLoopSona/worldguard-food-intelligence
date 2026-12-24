# AI assistance, validation status, and ownership notes

## AI assistance actually provided

ChatGPT was used to draft the Streamlit UI, modular Python scoring functions, synthetic-data fixtures, scenario calculations, alert thresholds, documentation and automated tests. The user must inspect code, run app interactions, and be able to describe how and why each component works. Do not claim the software was coded without AI assistance.

## Actual verification carried out in the chat environment

- Python source files compiled successfully with `python -m py_compile`.
- The Python test suite ran locally: **13 passing tests**.
- Plotly country and India chart objects serialized successfully in a direct smoke check.
- GitHub upload succeeded after the repository permissions were updated. All 24 files were read back from `main` and matched the verified source ZIP before this documentation-only status update.
- Python syntax compilation passed again after materializing the saved package; pytest was not installed in that later environment, so the 13-test result refers to the earlier run.

## Live deployment and browser smoke test — 25 December 2026

- Public Streamlit URL: https://worldguard-intelligence.streamlit.app/ (provided by the participant and successfully opened in a separate browser).
- All eight screens loaded: Command Center, Global Risk Map, Country Intelligence, India Radar, Crisis Simulator, Early Warnings, Data Explorer and Methodology.
- Country selector changed the synthetic profile from Argentina (58.5) to India (60.6 displayed; underlying 60.65).
- Crisis Simulator (Argentina): increasing the hypothetical food-price component by 5 points changed GFVS from 58.5 to 60.0, a +1.5 point change.
- Early Warnings: increasing the component threshold from 65 to 85 changed demo review flags from 7 to 3 at a fixed overall threshold of 70.
- Data Explorer displayed the synthetic dataset and CSV export control. A World Bank request for Argentina returned dated general CPI inflation and GDP per capita values with source links.
- The map and desktop dashboard rendered successfully.

## Version 0.2 Evidence Lab — 25 December 2026

- Added four FAO food indicators via World Bank WDI, annual observations with explicit missing years, same-year comparison, raw units and source URLs. They are separate from GFVS.
- Six new offline unittest cases passed for parsing, missing values, aligned years, allowed indicator IDs, conflicting values, and partial fetch failures. Python syntax checking also passed.
- The updated public app rendered Evidence Lab. Live requests for India and Bangladesh returned the food production index (2024: 139.26 and 135.38, base 2014–2016 = 100) and prevalence of undernourishment (2024: 9.8% and 8.2%). Both displayed a common 2024 reporting year; the chart and CSV export control rendered. These values are published observations/estimates, not GFVS and may be revised.
- Cereal yield and moderate/severe food insecurity are included as selectable indicators; their deployed requests were not independently tested yet.

## Remaining validation

- Actual CSV download contents, mobile layout, broader filter/selector edge cases, repeated production availability and all external indicator/country combinations were not exhaustively tested.
- No operational or scientific validation of GFVS is implied by the successful application smoke tests. Exact competition SQL/notebook, 12 business answers and CFO memo requirements depend on the assigned brief.

## Technical and scientific caveats

- GFVS scores and state scores are entirely synthetic placeholders, not verified observations.
- Chart-only country trend is generated from a deterministic illustrative pattern, not an observed historical series.
- The weights and score bands are unvalidated prototypes.
- The scenario changes are to score components in points, not real economic/meteorological shock forecasts.
- Alerts are demo-rule outputs, not operational emergency notices.
- India geographic points use approximate capital locations, not actual state boundaries.
- Country samples are incomplete and selectively chosen; the global map must not be treated as a representative complete dataset.
- Published World Bank consumer price inflation is **not a food-price inflation indicator** and is not plugged into GFVS.

## Mandatory competition brief

The general AccioJob Round 2 rules specify a fresh repository, live link, demonstration, code understanding, and an AI walkthrough. The specific assigned problem brief and mandatory rubric were not supplied in chat. Check those before submitting WORLDGUARD; it may not address mandatory task-specific requirements.
