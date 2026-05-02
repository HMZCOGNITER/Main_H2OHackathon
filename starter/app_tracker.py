"""Tracker shape — use if the prompt asks you to LOG entries over time.

Pattern: form → append to st.session_state → display table + chart.

Use cases this fits:
- Track household water usage day-by-day
- Log incidents / sightings / readings
- Personal water budget tracker
- Conservation streak / habit tracker

To use: rename this to app.py, then customize.
"""
import streamlit as st
import pandas as pd

# ── Page setup ──────────────────────────────────────────────
st.set_page_config(
    page_title="Tracker",                   # CHANGE
    page_icon="💧",
    layout="centered",
)

st.title("💧 Tracker Title")                 # CHANGE
st.caption("Log entries below. Chart updates as you go.")

# ── Session state init ──────────────────────────────────────
# This list survives reruns. Streamlit re-runs the script every interaction,
# so anything we want to persist goes in st.session_state.
if "entries" not in st.session_state:
    st.session_state.entries = []

# ── Entry form ──────────────────────────────────────────────
st.subheader("Log an entry")

with st.form("entry_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        value = st.number_input(
            "Value (gallons / units)",       # CHANGE
            min_value=0.0,
            value=10.0,
            step=1.0,
        )
    with col2:
        category = st.selectbox(
            "Category",                      # CHANGE
            ["Shower", "Toilet", "Laundry", "Dishes", "Garden", "Other"],
        )
    note = st.text_input("Note (optional)")
    submitted = st.form_submit_button("Add entry")

    if submitted:
        st.session_state.entries.append({
            "time": pd.Timestamp.now(),
            "value": value,
            "category": category,
            "note": note,
        })
        st.success(f"Added: {value} ({category})")

# ── Display log ─────────────────────────────────────────────
if st.session_state.entries:
    df = pd.DataFrame(st.session_state.entries)

    st.divider()
    st.subheader("Your log")

    # Headline metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Total entries", len(df))
    m2.metric("Total value", f"{df['value'].sum():.0f}")
    m3.metric("Average", f"{df['value'].mean():.1f}")

    # Chart of values over time
    chart_df = df.set_index("time")["value"]
    st.line_chart(chart_df)

    # Optional: breakdown by category
    with st.expander("Breakdown by category"):
        by_cat = df.groupby("category")["value"].sum()
        st.bar_chart(by_cat)

    # The full log
    with st.expander("All entries"):
        st.dataframe(df.sort_values("time", ascending=False), use_container_width=True)

    # Reset button (for demo purposes — judges love a working reset)
    if st.button("Clear all entries"):
        st.session_state.entries = []
        st.rerun()

else:
    st.info("Add your first entry above to get started.")

# ── About ───────────────────────────────────────────────────
with st.expander("How this works"):
    st.write(
        "Plain-English methodology paragraph. "                           # CHANGE
        "Mention what gets tracked, why it matters, and any benchmarks."
    )
