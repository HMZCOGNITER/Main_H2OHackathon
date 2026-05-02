"""Starter template — copy this folder on hackathon day, then customize.

    cp -r starter may2
    cd may2
    streamlit run app.py

Sections marked CHANGE need editing for your actual prompt.
Sections marked PICK ONE need you to delete the other options.
"""
import streamlit as st
import pandas as pd
import json

# ── Page setup ──────────────────────────────────────────────
st.set_page_config(
    page_title="App Name",            # CHANGE
    page_icon="💧",
    layout="centered",                # or "wide" for dashboards
)

st.title("💧 App Title")                # CHANGE
st.caption("One-line tagline describing what this app does.")  # CHANGE

# ── Load data ───────────────────────────────────────────────
# PICK ONE loader, delete the others.

# JSON file (list of dicts inside a key):
# with open("data.json") as f:
#     raw = json.load(f)
# df = pd.DataFrame(raw["YOUR_KEY"])

# Google Sheets (public, by URL — replace SHEET_ID):
# SHEET_ID = "REPLACE_ME"
# df = pd.read_csv(f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv")

# Excel file:
# df = pd.read_excel("data.xlsx")

# CSV with comma-formatted numbers:
# df = pd.read_csv("data.csv", thousands=",")

# If you have a date column, convert it:
# df["date"] = pd.to_datetime(df["date"])

# ── User inputs ─────────────────────────────────────────────
st.subheader("Your inputs")

col1, col2 = st.columns(2)
with col1:
    input1 = st.number_input(
        "Input 1 label",              # CHANGE
        min_value=0,
        max_value=1000,
        value=50,
        step=1,
        help="Tooltip explaining input 1",
    )
with col2:
    input2 = st.number_input(
        "Input 2 label",              # CHANGE
        min_value=0,
        max_value=1000,
        value=50,
        step=1,
        help="Tooltip explaining input 2",
    )

st.divider()

# ── Compute ─────────────────────────────────────────────────
# Your real calculation goes here.
result = input1 + input2              # CHANGE — placeholder math

# Bucket into a tier (adjust thresholds for your domain).
if result > 75:
    tier, alert_fn, emoji = "High", st.error, "🔴"
elif result > 50:
    tier, alert_fn, emoji = "Moderate", st.warning, "🟠"
elif result > 25:
    tier, alert_fn, emoji = "Low", st.info, "🟡"
else:
    tier, alert_fn, emoji = "Very Low", st.success, "🟢"

# ── Headline ────────────────────────────────────────────────
st.subheader("Result")

m1, m2, m3 = st.columns(3)
m1.metric("Risk tier", f"{emoji} {tier}")
m2.metric("Score", f"{result}")
m3.metric("Detail", "—", help="optional context")

# ── Chart (uncomment when you have data loaded) ─────────────
# st.subheader("Historical context")
# st.line_chart(df.set_index("date")["column_name"])
# st.caption("One sentence explaining the chart.")

# ── Takeaway ────────────────────────────────────────────────
alert_fn(f"Practical action sentence here. Score: {result}.")  # CHANGE

# ── About (collapsed by default — judges click if interested) ──
with st.expander("How this works"):
    st.write(
        "Plain-English methodology in one short paragraph. "  # CHANGE
        "Mention the data source, the calculation, and the main assumption. "
        "Acknowledge one limitation honestly."
    )
