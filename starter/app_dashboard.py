"""Dashboard shape — use if the prompt asks you to EXPLORE a dataset.

Pattern: load data → sidebar filters → multiple views via tabs.

Use cases this fits:
- County-wide reservoir / well overview
- Compare regions, stations, time periods
- Drill into a dataset across multiple metrics
- Multi-site monitoring tool

To use: rename this to app.py, then customize.
"""
import streamlit as st
import pandas as pd
import json

# ── Page setup ──────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard",                  # CHANGE
    page_icon="💧",
    layout="wide",                           # dashboards want full width
)

st.title("💧 Dashboard Title")                # CHANGE
st.caption("One-line description of what this dashboard shows.")  # CHANGE

# ── Load data ───────────────────────────────────────────────
# PICK ONE loader, delete the others.

# JSON file (list of dicts inside a key):
# with open("data.json") as f:
#     raw = json.load(f)
# df = pd.DataFrame(raw["YOUR_KEY"])

# Google Sheets (public, by URL — replace SHEET_ID):
# SHEET_ID = "REPLACE_ME"
# df = pd.read_csv(f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv")

# Excel:
# df = pd.read_excel("data.xlsx")

# Placeholder data so the template runs without your data file:
df = pd.DataFrame({
    "date": pd.date_range("2020-01-01", periods=72, freq="MS"),
    "site": (["Site A"] * 24 + ["Site B"] * 24 + ["Site C"] * 24),
    "value": [50 + i * 0.3 + (i % 12 - 6) * 2 for i in range(72)],
})
df["date"] = pd.to_datetime(df["date"])

# ── Sidebar filters ─────────────────────────────────────────
with st.sidebar:
    st.header("Filters")

    sites = st.multiselect(
        "Site / Location",                    # CHANGE
        options=sorted(df["site"].unique()),
        default=sorted(df["site"].unique()),
    )

    date_range = st.date_input(
        "Date range",
        value=(df["date"].min().date(), df["date"].max().date()),
        min_value=df["date"].min().date(),
        max_value=df["date"].max().date(),
    )

# ── Apply filters ───────────────────────────────────────────
filtered = df[df["site"].isin(sites)]
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[
        (filtered["date"] >= pd.Timestamp(date_range[0]))
        & (filtered["date"] <= pd.Timestamp(date_range[1]))
    ]

# ── Headline metrics ────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)
m1.metric("Records", f"{len(filtered):,}")
m2.metric("Sites", filtered["site"].nunique())
m3.metric("Average", f"{filtered['value'].mean():.1f}" if len(filtered) else "—")
m4.metric("Latest", f"{filtered['value'].iloc[-1]:.1f}" if len(filtered) else "—")

st.divider()

# ── Tabbed views ────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📈 Trend", "📊 By Site", "📋 Data"])

with tab1:
    st.subheader("Trend over time")
    if len(filtered):
        # Pivot so each site is its own line
        trend = filtered.pivot_table(
            index="date", columns="site", values="value", aggfunc="mean"
        )
        st.line_chart(trend)
    else:
        st.info("No data for the selected filters.")

with tab2:
    st.subheader("Average by site")
    if len(filtered):
        by_site = filtered.groupby("site")["value"].mean().sort_values()
        st.bar_chart(by_site)
    else:
        st.info("No data for the selected filters.")

with tab3:
    st.subheader("Filtered data")
    st.dataframe(
        filtered.sort_values("date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

# ── About ───────────────────────────────────────────────────
with st.expander("About this dashboard"):
    st.write(
        "Plain-English description of the data, time range, and source. "  # CHANGE
        "Note any caveats or assumptions."
    )
