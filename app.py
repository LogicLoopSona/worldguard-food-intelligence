"""WORLDGUARD: an explainable, synthetic-data-first food-intelligence MVP.

Run: streamlit run app.py
All provided GFVS country and India values are *synthetic demonstration data*.
Separate optional World Bank context is live when requested and available.
"""
from __future__ import annotations

from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

from worldguard.alerts import build_alert
from worldguard.evidence import (EVIDENCE, SOURCE as EVIDENCE_SOURCE, fetch_comparison,
                                 latest_common_year, source_url as evidence_source_url)
from worldguard.data import illustrative_trend, load_countries, load_india
from worldguard.scenarios import scenario_comparison
from worldguard.scoring import COMPONENTS, calculate_gfvs, contributions, screening_band
from worldguard.worldbank import INDICATORS, latest_observation

st.set_page_config(page_title="WORLDGUARD | Food Intelligence", page_icon="🌍", layout="wide",
                   initial_sidebar_state="expanded")

# Styles are embedded so the Community Cloud deployment has no external CSS dependencies.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, .stApp {font-family:'DM Sans',sans-serif !important;}
.stApp {background:radial-gradient(ellipse at 15% 0%,#142c43 0%,#09182a 37%,#071324 100%);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#0b1d30,#081626);border-right:1px solid #244157;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label {border-radius:10px;padding:7px 9px;}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {background:#17354b;}
[data-testid="stHeader"] {background:rgba(7,19,36,.5)}
[data-testid="stMetric"] {background:linear-gradient(145deg,#172d44,#10253b);padding:17px 20px;border:1px solid #28465d;border-radius:18px;min-height:125px;}
[data-testid="stMetricLabel"] {color:#a3b8cd !important;font-weight:600;}
[data-testid="stMetricValue"] {color:#eefbff !important;font-family:'Manrope',sans-serif;font-weight:800;}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif !important;letter-spacing:-.04em;color:#f1f8ff !important;}
h1 {font-weight:800 !important;font-size:2.55rem !important;line-height:1.14 !important;}
h3 {font-size:1.28rem !important;}
p,li {color:#c6d8e8;}
.stCaption, small {color:#91abc3 !important;}
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {border-radius:14px;overflow:hidden;}
.stButton>button, [data-testid="stDownloadButton"] button {background:linear-gradient(135deg,#16a897,#1cb9aa);color:#041d26;border:0;border-radius:11px;font-weight:800;padding:.55rem 1.05rem;}
.stButton>button:hover, [data-testid="stDownloadButton"] button:hover {background:#45dfc9;color:#02191f;}
[data-testid="stTabs"] button {font-weight:600;}
.wg-brand {color:#f4fbff;font-size:22px;font-weight:800;letter-spacing:-1px;font-family:'Manrope';}
.wg-brand-dot {color:#2cd9c5;}
.wg-brand-sub {color:#84acc1;letter-spacing:2.4px;text-transform:uppercase;font-size:9px;font-weight:800;}
.wg-overline {font-size:11px;letter-spacing:2.1px;color:#34d5c0;text-transform:uppercase;font-weight:800;margin:9px 0 5px;}
.wg-hero {background:linear-gradient(114deg,rgba(31,70,91,.92),rgba(16,37,60,.86));border:1px solid #316174;border-radius:22px;padding:32px 34px 24px;margin:14px 0 26px;}
.wg-hero-title {font-family:'Manrope';font-weight:800;font-size:34px;line-height:1.15;color:#eefbff;letter-spacing:-1.6px;}
.wg-hero-sub {font-size:15px;color:#bed2df;max-width:680px;margin-top:11px;line-height:1.65;}
.wg-pill {display:inline-block;border:1px solid #286b65;background:#133e3e;color:#5de7d4;padding:5px 12px;border-radius:80px;font-size:10px;letter-spacing:1px;font-weight:800;}
.wg-amber {border-color:#7a6030;background:#45371e;color:#f6cf77;}
.wg-caption {font-size:12px;color:#a1b6c8;line-height:1.5;}
.wg-panel {background:linear-gradient(140deg,#152c42,#11253a);border:1px solid #28455a;border-radius:18px;padding:18px 21px;margin-bottom:14px;}
.wg-panel-title {font-family:'Manrope';font-size:14px;color:#e5f2fa;font-weight:800;}
.wg-panel-desc {font-size:12px;color:#a0b8c9;margin-top:7px;line-height:1.5;}
.wg-accent {color:#38dcca;font-weight:800;}
.wg-foot {padding:23px 0 6px;font-size:11px;color:#7799ad;border-top:1px solid #284254;margin-top:32px;}
@media(max-width:780px){.wg-hero{padding:18px 16px}.wg-hero-title{font-size:25px}h1{font-size:2rem!important}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def country_data() -> pd.DataFrame:
    return load_countries()


@st.cache_data(show_spinner=False)
def india_data() -> pd.DataFrame:
    return load_india()


@st.cache_data(ttl=3600, show_spinner=False)
def world_bank_context(iso3: str) -> list[dict]:
    result = []
    for code in INDICATORS:
        value = latest_observation(iso3, code)
        if value is not None:
            result.append(value)
    return result


COUNTRIES = country_data()
INDIA = india_data()

COLOR_SCALE = [(0, "#24bfa3"), (.32, "#56c6a9"), (.55, "#f4c76b"), (.78, "#ea8468"), (1, "#ef5573")]
CHART_BG = "rgba(0,0,0,0)"


def page_heading(eyebrow: str, heading: str, supporting: str):
    st.markdown(f'<div class="wg-overline">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(heading)
    st.caption(supporting)


def figure_style(fig: go.Figure, height: int = 400) -> go.Figure:
    fig.update_layout(paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
                      font=dict(color="#c9dbea", family="DM Sans", size=12),
                      height=height, margin=dict(l=10, r=10, t=27, b=14),
                      legend=dict(bgcolor=CHART_BG),
                      coloraxis_colorbar=dict(title="Score", thickness=9, len=.7))
    fig.update_xaxes(gridcolor="rgba(127,173,197,.10)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(127,173,197,.10)", zeroline=False)
    return fig


def globe_map(frame: pd.DataFrame, height: int = 430) -> go.Figure:
    fig = px.choropleth(frame, locations="iso3", color="gfvs", hover_name="country",
                        custom_data=["iso3", "band"],
                        color_continuous_scale=COLOR_SCALE, range_color=(0, 100),
                        hover_data={"gfvs": ":.1f", "band": True, "iso3": False})
    fig.update_geos(projection_type="natural earth", bgcolor=CHART_BG, showframe=False,
                    showcountries=True, countrycolor="#35556d", showcoastlines=True,
                    coastlinecolor="#456377", showland=True, landcolor="#152a3c",
                    showocean=True, oceancolor="#0b2136")
    return figure_style(fig, height)


def dimensions_chart(row: dict, compact: bool = False) -> go.Figure:
    entries = contributions(row)
    if not entries:
        return go.Figure()
    frame = pd.DataFrame(entries)
    fig = go.Figure(go.Bar(
        y=frame["dimension"], x=frame["component"], orientation="h",
        marker_color=["#25c7ad", "#65a9d9", "#f2c468", "#e77a77"][:len(frame)],
        text=[f"{x:.0f}" for x in frame["component"]], textposition="outside",
        hovertemplate="%{y}: %{x:.1f}/100<extra></extra>"))
    fig.update_layout(showlegend=False, xaxis=dict(range=[0, 112], title="Component score / 100"),
                      yaxis=dict(autorange="reversed"))
    return figure_style(fig, 255 if compact else 355)


def labeled_warning():
    st.markdown('<span class="wg-pill wg-amber">SYNTHETIC DEMO DATA — NOT LIVE GFVS</span>',
                unsafe_allow_html=True)
    st.caption("Country and India scores are invented solely to demonstrate interactions; they must not be interpreted as observed hunger or food-security conditions.")


def source_panel():
    st.markdown("""<div class="wg-panel"><div class="wg-panel-title">Data trust · Explicit provenance</div>
    <div class="wg-panel-desc">Global and India screening values: synthetic demonstration only. Published FAO food indicators and World Bank economic context are fetched separately with their reporting years and source URLs. The two are never blended.</div></div>""", unsafe_allow_html=True)


st.sidebar.markdown('<div class="wg-brand">◎ WORLD<span class="wg-brand-dot">GUARD</span></div>'
                    '<div class="wg-brand-sub">FOOD INTELLIGENCE SYSTEM</div>', unsafe_allow_html=True)
st.sidebar.write("")
PAGES = ["Command Center", "Global Risk Map", "Country Intelligence", "India Radar",
         "Crisis Simulator", "Early Warnings", "Evidence Lab", "Data Explorer", "Methodology"]
icons = {"Command Center": "◈", "Global Risk Map": "◎", "Country Intelligence": "▣",
         "India Radar": "◉", "Crisis Simulator": "⚡", "Early Warnings": "△",
         "Evidence Lab": "✦", "Data Explorer": "▤", "Methodology": "◇"}
selected = st.sidebar.radio("NAVIGATION", PAGES, format_func=lambda x: f"{icons[x]}   {x}")
st.sidebar.divider()
st.sidebar.markdown('<span class="wg-pill">● SYSTEM DEMO ONLINE</span>', unsafe_allow_html=True)
st.sidebar.caption("Proof-of-concept interface. No verified GFVS scores or automated emergency predictions.")
st.sidebar.markdown("[Source & documentation](https://github.com/LogicLoopSona/worldguard-food-intelligence)")


if selected == "Command Center":
    st.markdown("""<div class="wg-hero">
      <div class="wg-overline">◈ GLOBAL VULNERABILITY INTELLIGENCE / WORLDGUARD v0.2</div>
      <div class="wg-hero-title">See the signal.<br>Understand the cause.</div>
      <div class="wg-hero-sub">One explainable workspace connecting price pressure, economic exposure, agricultural stress and production vulnerability — with transparent data-quality rules.</div>
      <div style="margin-top:20px"><span class="wg-pill">PROTOTYPE / INTERACTIVE</span> &nbsp;
      <span class="wg-pill wg-amber">SYNTHETIC DEMONSTRATION</span></div>
    </div>""", unsafe_allow_html=True)
    a, b, c, d = st.columns(4)
    a.metric("Demo countries", f"{len(COUNTRIES):02}", help="Synthetic score dataset, not world coverage")
    b.metric("Elevated demo signals", int(COUNTRIES.band.isin(["Elevated", "High"]).sum()))
    c.metric("Mean synthetic score", f"{COUNTRIES.gfvs.mean():.1f} /100")
    d.metric("Indicators monitored", "04", help="All four are synthetic 0–100 dimensions")
    labeled_warning()
    left, right = st.columns([1.75, 1], gap="large")
    with left:
        st.subheader("Global screening overview")
        st.plotly_chart(globe_map(COUNTRIES, 438), use_container_width=True,
                        config={"displaylogo": False})
        st.caption("Map colors reflect only the bundled demonstration values. Grey countries have no demo observation.")
    with right:
        st.subheader("Signals worth inspecting")
        for _, rec in COUNTRIES.nlargest(6, "gfvs").iterrows():
            st.markdown(f'<div class="wg-panel"><div class="wg-panel-title">{rec["country"]} '
                        f'<span style="float:right;color:#56e0c8;font-size:21px">{rec["gfvs"]:.0f}</span></div>'
                        f'<div class="wg-panel-desc">{rec["region"]} · {rec["band"]} · synthetic</div></div>',
                        unsafe_allow_html=True)
    st.info("Need actual published food observations? Open Evidence Lab from the sidebar to compare FAO/WDI food metrics for India and other countries.")
    st.subheader("Four dimensions, one explainable signal")
    cols = st.columns(4)
    for col, (_, (label, weight)) in zip(cols, COMPONENTS.items()):
        col.markdown(f'<div class="wg-panel"><div class="wg-overline">{int(weight*100)}% WEIGHT</div>'
                     f'<div class="wg-panel-title">{label}</div>'
                     f'<div class="wg-panel-desc">Transparent 0–100 component. Prototype weight; requires expert validation.</div></div>',
                     unsafe_allow_html=True)
    source_panel()

elif selected == "Global Risk Map":
    page_heading("GEO INTELLIGENCE", "Global Risk Map",
                 "Explore demo risk patterns with filters; map is interactive for zoom and hover.")
    labeled_warning()
    options = sorted(COUNTRIES.region.unique())
    reg, category = st.columns([1.5, 1])
    with reg:
        regions = st.multiselect("Regions", options, default=options)
    with category:
        categories = st.multiselect("Prototype screening bands", ["Lower", "Moderate", "Elevated", "High"],
                                    default=["Moderate", "Elevated", "High"])
    view = COUNTRIES[COUNTRIES.region.isin(regions) & COUNTRIES.band.isin(categories)]
    st.plotly_chart(globe_map(view, 515), use_container_width=True,
                    config={"displaylogo": False})
    if view.empty:
        st.info("No demo countries match these filters. Try adding another region or band.")
    else:
        st.dataframe(view[["country", "region", "gfvs", "band", "coverage_label"]]
                     .sort_values("gfvs", ascending=False), hide_index=True, use_container_width=True)
    st.caption("A real-world deployment would need reliable country harmonization, comparable data periods and a validated scoring method.")

elif selected == "Country Intelligence":
    page_heading("COUNTRY ANALYTICS", "Country Intelligence",
                 "Inspect the factors behind an example score, its component contribution and uncertainty.")
    labeled_warning()
    selected_country = st.selectbox("Choose country", sorted(COUNTRIES.country))
    rec = COUNTRIES[COUNTRIES.country == selected_country].iloc[0].to_dict()
    a,b,c,d = st.columns(4)
    a.metric("Example GFVS", f'{rec["gfvs"]:.1f} /100')
    b.metric("Prototype band", rec["band"])
    c.metric("Coverage", rec["coverage_label"])
    d.metric("Geography", rec["iso3"])
    st.caption(f'Country: {selected_country} · Region: {rec["region"]} · Source type: synthetic')
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        st.subheader("Component pressure breakdown")
        st.plotly_chart(dimensions_chart(rec), use_container_width=True)
    with right:
        st.subheader("Why this score?")
        parts = contributions(rec)
        table = pd.DataFrame(parts)
        table["effective_weight"] = (table["effective_weight"] * 100).round(1)
        table = table.rename(columns={"dimension":"Dimension", "component":"Component",
                                      "effective_weight":"Weight %", "contribution":"GFVS points"})
        st.dataframe(table, hide_index=True, use_container_width=True)
        st.info("Contributions add up to the screening score (allowing rounding). This transparency is a design feature, not proof the model is validated.")
    st.subheader("Illustrative trajectory")
    trend = illustrative_trend(rec)
    fig = px.area(trend, x="year", y="gfvs", markers=True, range_y=[0,100],
                  color_discrete_sequence=["#31d3ba"])
    fig.update_layout(yaxis_title="Synthetic GFVS", xaxis_title="Illustrative year", showlegend=False)
    st.plotly_chart(figure_style(fig, 255),use_container_width=True)
    st.caption("This time series is mathematically generated for UI demonstration. It does NOT describe actual historical food vulnerability.")

elif selected == "India Radar":
    page_heading("INDIA / SUBNATIONAL MONITORING", "India Radar",
                 "An India-focused extension concept, with state comparison and approximate geographic markers.")
    labeled_warning()
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.subheader("State-level demo radar")
        fig = px.scatter_geo(INDIA, lat="capital_lat", lon="capital_lon", hover_name="state",
                             color="gfvs", size="gfvs", size_max=28, scope="asia",
                             color_continuous_scale=COLOR_SCALE, range_color=(0,100),
                             hover_data={"gfvs": ":.1f", "band":True,"capital_lat":False,"capital_lon":False})
        fig.update_geos(lataxis_range=[6, 38], lonaxis_range=[66, 99],
                        showcountries=True,countrycolor="#46647b",showland=True,
                        landcolor="#182e44",showocean=True,oceancolor="#081d32",
                        bgcolor=CHART_BG,projection_type="mercator")
        st.plotly_chart(figure_style(fig, 420), use_container_width=True)
        st.caption("Markers approximate capital locations, not state polygons or state-wide observed conditions.")
    with right:
        st.subheader("Compare selected states")
        top = INDIA.nlargest(10,"gfvs").sort_values("gfvs")
        fig = px.bar(top, x="gfvs", y="state", orientation="h", color="gfvs",
                     color_continuous_scale=COLOR_SCALE, range_color=(0,100))
        fig.update_layout(xaxis_title="Demo score /100", yaxis_title="")
        st.plotly_chart(figure_style(fig,420), use_container_width=True)
    st.subheader("Inspect a state")
    sel_state = st.selectbox("State", sorted(INDIA.state))
    rec = INDIA[INDIA.state==sel_state].iloc[0].to_dict()
    x,y=st.columns([1,2])
    with x:
        st.metric("Synthetic state GFVS",f'{rec["gfvs"]:.1f} /100')
        st.markdown(f'**Screening band:** {rec["band"]}')
    with y:
        st.plotly_chart(dimensions_chart(rec,compact=True),use_container_width=True)
    st.info("To make India Radar operational, integrate and validate mandi prices, IMD rainfall and crop indicators with matching commodity, time and geography. None of those are represented by this synthetic dataset.")

elif selected == "Crisis Simulator":
    page_heading("DECISION SUPPORT / WHAT IF", "Crisis Simulator",
                 "Test hypothetical changes to components. These slider adjustments are score points, not forecasts or real percentage shocks.")
    labeled_warning()
    country = st.selectbox("Select baseline country",sorted(COUNTRIES.country))
    row = COUNTRIES[COUNTRIES.country==country].iloc[0].to_dict()
    st.subheader("Adjust hypothetical stress scores")
    ca,cb,cc,cd=st.columns(4)
    deltas={}
    for box, (name,(label,_)) in zip((ca,cb,cc,cd),COMPONENTS.items()):
        with box:
            deltas[name]=st.slider(label,-30,50,0,5,help="Change in component score points")
    outcome=scenario_comparison(row,deltas)
    before,after,difference=outcome["before"],outcome["after"],outcome["difference"]
    one,two,three=st.columns(3)
    one.metric("Baseline GFVS",f"{before:.1f} /100")
    two.metric("Hypothetical GFVS",f"{after:.1f} /100",delta=f"{difference:+.1f} points")
    three.metric("Scenario band",screening_band(after))
    left,right=st.columns([1,1],gap="large")
    with left:
        frame=pd.DataFrame({"State":["Baseline","What-if"],"Score":[before,after]})
        fig=px.bar(frame,x="State",y="Score",color="State",text_auto=".1f",
                   color_discrete_sequence=["#3b91c3","#2bd3bc"],range_y=[0,100])
        fig.update_layout(showlegend=False, yaxis_title="GFVS /100")
        st.plotly_chart(figure_style(fig,350),use_container_width=True)
    with right:
        compare=pd.DataFrame({"Dimension":[label for label,_ in COMPONENTS.values()],
                              "Baseline":[row[key] for key in COMPONENTS],
                              "What-if":[outcome["changed"][key] for key in COMPONENTS]})
        melted=compare.melt("Dimension",var_name="State",value_name="Score")
        fig=px.bar(melted,x="Score",y="Dimension",color="State",barmode="group",
                   color_discrete_sequence=["#3b91c3","#2bd3bc"],range_x=[0,100])
        st.plotly_chart(figure_style(fig,350),use_container_width=True)
    st.warning("Scenario assumptions are deliberately simple. Changing a food-price indicator by +10 score points does not mean a real price rise of 10%. Calibrate with historical evidence before real policy use.")

elif selected == "Early Warnings":
    page_heading("RULE-BASED FLAGS", "Early Warnings",
                 "Review explainable sample alerts. These are not real emergency alerts or validated trigger levels.")
    labeled_warning()
    t1,t2=st.columns(2)
    with t1:
        component_threshold=st.slider("Component warning threshold",50,85,65,5)
    with t2:
        score_threshold=st.slider("Overall score warning threshold",50,90,70,5)
    alerts=[build_alert(row.to_dict(),component_threshold,score_threshold)
            for _,row in COUNTRIES.iterrows()]
    alerts=[alert for alert in alerts if alert is not None]
    st.metric("Demo flags requiring review",len(alerts))
    if alerts:
        report=pd.DataFrame(alerts).sort_values("score",ascending=False)
        report["drivers"]=report.drivers.apply(lambda items:", ".join(items) or "Combined GFVS")
        st.dataframe(report.rename(columns={"country":"Country","score":"GFVS",
                                            "drivers":"Rule drivers","reason":"Rule explanation",
                                            "priority":"Action"}), hide_index=True,use_container_width=True)
        st.download_button("Export review list (CSV)",report.to_csv(index=False).encode(),
                           "worldguard_demo_alerts.csv","text/csv")
    else:
        st.info("No demo country meets the selected rules. Adjust the sliders to test another threshold.")
    st.markdown('<div class="wg-panel"><div class="wg-panel-title">Why rule-based?</div>'
                '<div class="wg-panel-desc">Alerts remain understandable and independently testable. '
                'They can flag unusual combinations for analyst review, but do not replace field assessments or validated food-security classifications.</div></div>',unsafe_allow_html=True)

elif selected == "Evidence Lab":
    page_heading("PUBLISHED FOOD INDICATORS", "Evidence Lab",
                 "Inspect real annual food and agriculture observations from FAO via World Bank WDI. Compare countries on the same indicator, unit and reporting year.")
    st.markdown('<span class="wg-pill">PUBLISHED DATA · FAO / WORLD BANK</span>', unsafe_allow_html=True)
    st.caption("These are published annual estimates, not a live emergency feed. They are not inputs to or validation of the synthetic GFVS.")
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        code = st.selectbox("Food indicator", list(EVIDENCE), format_func=lambda key: EVIDENCE[key]["label"])
    with right:
        choices = st.multiselect("Countries to compare (up to 4)", sorted(COUNTRIES.country),
                                 default=["India", "Bangladesh"], max_selections=4)
    start_year = st.slider("Start year", 2014, 2021, 2015)
    end_year = datetime.now(timezone.utc).year
    meta = EVIDENCE[code]
    st.markdown(f'**{meta["label"]}** · {meta["unit"]}')
    st.caption(meta["description"])
    st.markdown(f'[Official indicator metadata and data](https://data.worldbank.org/indicator/{code})')
    code_map = dict(zip(COUNTRIES.country, COUNTRIES.iso3))
    codes = tuple(code_map[name] for name in choices)
    query_key = (code, codes, start_year, end_year)
    if st.button("Load published evidence", disabled=not choices, key="evidence-fetch"):
        with st.spinner("Retrieving annual observations from World Bank WDI …"):
            results = fetch_comparison(codes, code, start_year, end_year)
            st.session_state["evidence_results"] = results
            st.session_state["evidence_key"] = query_key
            st.session_state["evidence_time"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    if not choices:
        st.info("Choose at least one country.")
    elif st.session_state.get("evidence_key") != query_key:
        st.info("Load evidence to retrieve the selected countries and indicator.")
    else:
        results = st.session_state["evidence_results"]
        series = {name: results[code_map[name]]["values"] for name in choices}
        years = list(range(start_year, end_year + 1))
        rows, status = [], []
        for name in choices:
            iso3 = code_map[name]
            observations = series[name]
            latest = max(observations, default=None)
            error = results[iso3]["error"]
            status.append({"Country": name, "Observations": len(observations),
                           "Latest year": str(latest) if latest is not None else "—",
                           "Latest value": observations[latest] if latest is not None else None,
                           "Status": ("Request failed" if error else "Available" if observations else "No published observations"),
                           "Source": evidence_source_url(iso3, code)})
            for year in years:
                rows.append({"country": name, "iso3": iso3, "year": year, "indicator": code,
                             "label": meta["label"], "value": observations.get(year), "unit": meta["unit"],
                             "status": "observed" if year in observations else "request_failed" if error else "missing",
                             "source": EVIDENCE_SOURCE, "source_url": evidence_source_url(iso3, code)})
        st.caption(f'Retrieved: {st.session_state["evidence_time"]} · {EVIDENCE_SOURCE}')
        st.subheader("Data coverage and latest published observations")
        st.dataframe(pd.DataFrame(status), hide_index=True, use_container_width=True,
                     column_config={"Source": st.column_config.LinkColumn("Source")})
        if any(entry["error"] for entry in results.values()):
            st.warning("One or more requests failed. Available countries are retained; failures are not treated as zero.")
        frame = pd.DataFrame(rows)
        if any(series.values()):
            st.subheader("Historical evidence · actual reported years")
            colors = ["#2dd4bf", "#7ab7ee", "#f6cc72", "#f18aa2"]
            fig = go.Figure()
            for i, name in enumerate(choices):
                fig.add_trace(go.Scatter(x=years, y=[series[name].get(year) for year in years],
                                         mode="lines+markers", name=name, connectgaps=False,
                                         line=dict(color=colors[i], width=2.5),
                                         hovertemplate="%{x}: %{y:,.2f}<extra>%{fullData.name}</extra>"))
            fig.update_layout(xaxis_title="Reporting year", yaxis_title=meta["unit"],
                              legend=dict(orientation="h", y=1.10))
            fig.update_xaxes(dtick=1, tickformat="d")
            st.plotly_chart(figure_style(fig, 410), use_container_width=True, config={"displaylogo": False})
            st.caption("Gaps represent missing observations; no interpolation or synthetic trend is used.")
            common = latest_common_year(series)
            st.subheader("Comparable-year snapshot")
            if common is None:
                st.info("No single published year covers all selected countries. Change the selection; latest values from different years are not directly compared.")
            else:
                comparison = pd.DataFrame([{"Country": name, "Value": series[name][common]} for name in choices])
                st.markdown(f"**Same reporting year: {common}**")
                bar = px.bar(comparison, x="Country", y="Value", color="Country",
                             color_discrete_sequence=colors, text_auto=".2f")
                bar.update_layout(showlegend=False, yaxis_title=meta["unit"])
                st.plotly_chart(figure_style(bar, 320), use_container_width=True)
        else:
            st.info("No data were returned for the selected countries and period. Choose another indicator or retry later.")
        st.subheader("Evidence export")
        st.download_button("Download published evidence CSV", frame.to_csv(index=False).encode("utf-8"),
                           f"worldguard_{code}_evidence.csv", "text/csv")
        st.caption("CSV includes requested years, missing-status flags, raw units, source URLs and indicator IDs. Missing values are blank, never zero.")
    source_panel()

elif selected == "Data Explorer":
    page_heading("SOURCE TRANSPARENCY", "Data Explorer",
                 "Inspect the demo dataset or request separately labeled published World Bank context.")
    tab_demo,tab_live=st.tabs(["◈ Synthetic score dataset", "◎ World Bank published context"])
    with tab_demo:
        labeled_warning()
        geography=st.radio("Dataset",["Global countries", "India states"],horizontal=True)
        data = COUNTRIES if geography=="Global countries" else INDIA
        st.dataframe(data,hide_index=True,use_container_width=True)
        st.download_button("Download displayed CSV",data.to_csv(index=False).encode("utf-8"),
                           "worldguard_demo_data.csv",mime="text/csv")
        st.caption("All listed component values and GFVS results here are synthetic; year labels on illustrative charts are invented.")
    with tab_live:
        st.markdown('<span class="wg-pill">PUBLISHED INDICATORS · EXTERNAL DATA</span>',unsafe_allow_html=True)
        st.markdown("**Live World Bank context is independent of GFVS.** General CPI inflation is not food-specific, and GDP per capita is not a direct household vulnerability measure.")
        country=st.selectbox("Country for published indicators",sorted(COUNTRIES.country),key="wb-country")
        iso3=COUNTRIES.loc[COUNTRIES.country==country,"iso3"].iloc[0]
        if st.button("Fetch World Bank indicators",key="wb-fetch"):
            try:
                with st.spinner("Requesting World Bank Indicators API …"):
                    st.session_state["wb_latest"]=world_bank_context(iso3)
                    st.session_state["wb_last_country"]=iso3
            except (requests.RequestException, ValueError, TypeError) as exc:
                st.session_state.pop("wb_latest",None)
                st.error(f"Could not retrieve published indicators: {type(exc).__name__}. Check API availability and retry.")
        if st.session_state.get("wb_last_country")==iso3 and "wb_latest" in st.session_state:
            records=st.session_state["wb_latest"]
            if records:
                for record in records:
                    st.markdown(f'**{record["label"]}:** {record["value"]:,.2f} {record["unit"]} '
                                f'· year {record["year"]} · [World Bank source]({record["source_url"]})')
                st.dataframe(pd.DataFrame(records),hide_index=True,use_container_width=True)
            else:
                st.info("No observations returned for the selected indicators.")
        st.caption("Each response is date-stamped by its published observation year. The external API may be temporarily unavailable. No World Bank value is used in synthetic GFVS calculations.")
    source_panel()

elif selected == "Methodology":
    page_heading("MODEL CARD / DOCUMENTATION", "Methodology & Limits",
                 "An auditable, provisional framework; no black-box famine predictions.")
    st.latex(r"\mathrm{GFVS}=0.30P+0.25E+0.25A+0.20F")
    st.caption("Equation applies when all four 0–100 components are present. With three, available weights are explicitly renormalized in this prototype.")
    method=pd.DataFrame({"Component":[label for label,_ in COMPONENTS.values()],
                         "Weight":[f"{int(weight*100)}%" for _,weight in COMPONENTS.values()],
                         "Meaning":["Food-price pressure proxy","Economic exposure proxy",
                                    "Climate / agriculture stress proxy","Food-production stress proxy"]})
    st.dataframe(method,hide_index=True,use_container_width=True)
    st.subheader("Evidence & missing-data rules")
    st.markdown("""
- Each component must be a **finite 0–100** value; invalid or missing values are excluded, **never replaced by zero**.
- Fewer than **3 of 4** components: **Insufficient evidence** (score suppressed).
- With 3 available components, the prototype transparently **renormalizes available weights**.
- Scores must be accompanied by coverage, reporting period, original raw indicators and source links before operational use.
- Prototype bands: **0–24 Lower, 25–49 Moderate, 50–74 Elevated, 75–100 High**. Not validated thresholds.
""")
    st.subheader("Limits and responsible use")
    st.warning("GFVS is an unvalidated screening design, not an official food-insecurity index, famine classification, hunger forecast, or automated resource-allocation rule.")
    st.markdown("""
Country averages can conceal subnational crises. Climate and production stress are indirect indicators. Price, poverty and food-security measurements may have incompatible time periods. Conflict and access barriers are not modeled. Testing, source harmonization, sensitivity analysis, field validation and expert review are required.

**Potential verified integrations:** [World Bank Open Data](https://data.worldbank.org/) · [FAOSTAT](https://www.fao.org/faostat/) · [WFP / HDX](https://data.humdata.org/) · [Agmarknet](https://agmarknet.gov.in/) · [India Meteorological Department](https://mausam.imd.gov.in/).

**Technical transparency:** The scoring logic is isolated in `worldguard/scoring.py`; scenario logic is in `worldguard/scenarios.py`; rules in `worldguard/alerts.py`; optional published context in `worldguard/worldbank.py`; food-indicator retrieval and common-year comparison in `worldguard/evidence.py`.
""")

st.markdown("""<div class="wg-foot">WORLDGUARD / v0.2 · Competition Build-track demonstrator · Synthetic GFVS scores ·
    FAO and World Bank published evidence available separately · Not for emergency or public-policy decisions</div>""",
    unsafe_allow_html=True)
