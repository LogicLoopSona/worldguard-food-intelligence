# AI assistance, validation status, and ownership notes

## AI assistance actually provided

ChatGPT was used to draft the Streamlit UI, modular Python scoring functions, synthetic-data fixtures, scenario calculations, alert thresholds, documentation and automated tests. The user must inspect code, run app interactions, and be able to describe how and why each component works. Do not claim the software was coded without AI assistance.

## Actual verification carried out in the chat environment

- Python source files compiled successfully with `python -m py_compile`.
- The Python test suite ran locally: **13 passing tests**.
- Plotly country and India chart objects serialized successfully in a direct smoke check.
- GitHub upload succeeded after the repository permissions were updated. All 24 files were read back from `main` and matched the verified source ZIP before this documentation-only status update.
- Python syntax compilation passed again after materializing the saved package; pytest was not installed in that later environment, so the 13-test result refers to the earlier run.

## Not yet verified

- Streamlit full app runtime/GUI. The execution environment could not install Streamlit due to lack of network access, so the app was **not launched in a real Streamlit browser** here.
- External World Bank API connectivity and responses (API format was tested with a mocked response; live network was not validated here).
- Streamlit live app creation or public link: **not completed** in this environment.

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
