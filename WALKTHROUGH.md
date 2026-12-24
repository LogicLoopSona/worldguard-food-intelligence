# WORLDGUARD — 15–20 minute AI walkthrough guide

> The official competition requests your own explanation. **Do not memorize claims you cannot substantiate.** Open the app, inspect the code, run tests, and be transparent about AI involvement.

## Suggested demo timeline

- **0:00–2:00** — Problem: food stress has several dimensions; fragmented sources are hard to compare. State the limits of a prototype score.
- **2:00–4:00** — Architecture: `app.py` runs UI, `worldguard/` contains independent scoring, alert, scenario and data functions.
- **4:00–6:30** — Command Center and Global Risk Map: explain filters, Plotly, demo labels and geography coverage.
- **6:30–9:00** — Country Intelligence: explain component weights, coverage and the demonstration-only trend.
- **9:00–11:30** — Crisis Simulator: change sliders; explain they are **component score-point changes**, not real inflation forecasts.
- **11:30–13:00** — Early Warnings: adjust rules and show alert drivers.
- **13:00–14:30** — India Radar: show state markers and explain why they are *not* true state polygon areas or operational monitoring.
- **14:30–16:00** — Data Explorer: export synthetic CSV; fetch optional published World Bank economic indicators (if API available).
- **16:00–18:00** — Run unit tests and discuss edge cases, missing values and rule validation.
- **18:00–20:00** — AI use, challenges, limitations and future milestones.

## Key questions to explain in your own words

**Why these 4 dimensions?** They reflect complementary potential pressures, but do not directly measure all household food-security outcomes.

**Why weights 30/25/25/20?** Provisional design proposal, chosen for an explainable MVP. Not empirically validated. A real system needs expert input and sensitivity tests.

**What if production is missing?** Score with remaining 3 dimensions, renormalizing their weights explicitly. If fewer than 3 exist, suppress the score.

**Why not an AI famine prediction?** No validated predictive training, ground truth, or field checks exist here; saying so would mislead users.

**Where is real data used?** Only the separately labeled World Bank context panel, when the user requests API data and it succeeds. The 25-country GFVS and 12 India states are synthetic.

**What if API fails?** Error is caught, and the application remains functional. World Bank data is never required to load the app.

**What broke, and how did you fix it?** Document *actual* bugs encountered locally/deployment; do not invent incidents. Run `python -m pytest -q` and check Streamlit deployment logs.

**Where did AI help?** ChatGPT helped draft architecture, Streamlit UI, Python modules, tests, docs and deployment steps. The participant must review and understand each component; independently test behavior and acknowledge remaining gaps.

## Honest build limitations

- No empirical validation of GFVS.
- No linked or live global food price, weather, or production sources yet.
- Synthetic time series is a UI placeholder, not observed history.
- Demo alerts are rules, not official emergencies.
- India capital coordinates are approximate markers, not state boundaries.
- Verify the **specific AccioJob task rubric** before claiming this satisfies mandatory requirements.

## Submission template (edit after real deployment)

**Repository:** `https://github.com/LogicLoopSona/worldguard-food-intelligence`

**Live app:** `[paste actual deployed public streamlit.app URL]`

**Three-line description:**
1. WORLDGUARD is a multi-dimensional, explainable food-vulnerability screening demonstrator with interactive global and India-focused exploration.
2. The prototype includes score breakdowns, scenario simulation, review alerts, and data provenance, with clearly labeled synthetic screening data.
3. An optional World Bank API integration displays independently sourced, dated economic context, while the scoring methodology and limitations remain fully transparent.
