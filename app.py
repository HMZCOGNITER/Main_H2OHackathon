"""Water Watch SJ — compound-risk water awareness app.

San Joaquin County water signals (snowpack, precipitation, reservoir) merged
into a single compound-risk readout. Built for the 2026 H2O Hackathon.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data
import risk

# --------------------------------------------------------------------------- #
# Page config — must be first Streamlit call
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="Water Watch SJ",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- #
# Sidebar — mode switcher + provenance
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.title("💧 Water Watch SJ")
    st.caption("Compound water-risk signals for San Joaquin County")

    st.divider()
    mode_label = st.radio(
        "Who are you?",
        ["🏘️ Citizen", "🌾 Farmer", "👔 Manager"],
        index=0,
        help="Switch the language to match what you actually need to decide.",
    )
    mode = {"🏘️ Citizen": "citizen", "🌾 Farmer": "farmer", "👔 Manager": "manager"}[mode_label]

    st.divider()
    # Date scrubber populated after data load (placeholder block; real slider
    # lives below the load step so we know how many records exist).
    st.markdown(
        "**About the signals**  \n"
        "Snowpack, precipitation, and reservoir levels are each tracked as a "
        "percent of normal. The app counts how many are in their concerning "
        "range and surfaces the *combination* — that's the compound risk."
    )

# --------------------------------------------------------------------------- #
# Load + summarize
# --------------------------------------------------------------------------- #
try:
    df, source = data.load_data()
except Exception as exc:  # network + fallback both failed
    st.error(f"Could not load water data: {exc}")
    st.stop()

snap = data.latest_snapshot(df)
risk_now = risk.compound_risk(snap["snowpack"], snap["precip"], snap["reservoir"])

if source == "fallback":
    st.info(
        "Showing bundled snapshot data (live API was unreachable). Numbers are still "
        "from the official hackathon dataset, just cached locally.",
        icon="📦",
    )

# --------------------------------------------------------------------------- #
# Compound risk banner — full width, color coded
# --------------------------------------------------------------------------- #
banner_html = f"""
<div style="
    background: linear-gradient(90deg, {risk_now['color']}33, {risk_now['color']}11);
    border-left: 8px solid {risk_now['color']};
    padding: 18px 24px;
    border-radius: 12px;
    margin: 4px 0 18px 0;
">
    <div style="font-size: 13px; letter-spacing: 2px; color: #94a3b8; text-transform: uppercase;">
        Compound risk · {snap['date'].strftime('%B %Y')}
    </div>
    <div style="display: flex; align-items: baseline; gap: 16px; margin-top: 4px;">
        <div style="font-size: 38px; font-weight: 800; color: {risk_now['color']};">
            {risk_now['label']}
        </div>
        <div style="font-size: 16px; color: #E8EEF4;">
            {risk_now['headline']}
        </div>
    </div>
    <div style="margin-top: 6px; font-size: 14px; color: #94a3b8;">
        {risk_now['bad_count']} of 3 signals in concerning range.
    </div>
</div>
"""
st.markdown(banner_html, unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Three signal cards
# --------------------------------------------------------------------------- #
def signal_card(col, emoji: str, name: str, value: float, delta: float, bands, signal_key: str):
    band = risk.classify(value, bands)
    flagged = risk_now["flags"].get(signal_key, False)
    with col:
        st.metric(
            label=f"{emoji}  {name}",
            value=f"{value:.0f}%",
            delta=f"{delta:+.0f}% vs prev month",
            delta_color="off",
        )
        badge_bg = band.color
        st.markdown(
            f"""
            <div style="
                display: inline-block;
                background: {badge_bg}22;
                color: {badge_bg};
                border: 1px solid {badge_bg};
                padding: 4px 10px;
                border-radius: 999px;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 0.5px;
            ">{band.label.upper()}{' · CONCERNING' if flagged else ''}</div>
            """,
            unsafe_allow_html=True,
        )

c1, c2, c3 = st.columns(3)
signal_card(c1, "❄️", "Snowpack",      snap["snowpack"],  snap["snowpack_delta"],  risk.SNOWPACK_BANDS,  "snowpack")
signal_card(c2, "🌧️", "Precipitation", snap["precip"],    snap["precip_delta"],    risk.PRECIP_BANDS,    "precip")
signal_card(c3, "🏞️", "Reservoir",     snap["reservoir"], snap["reservoir_delta"], risk.RESERVOIR_BANDS, "reservoir")

st.markdown("&nbsp;", unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# What this means for you
# --------------------------------------------------------------------------- #
heading_for_mode = {
    "citizen": "What this means for you",
    "farmer":  "What this means for your farm",
    "manager": "What this means for your system",
}
st.subheader(heading_for_mode[mode])

bullets = risk.what_this_means(mode, risk_now)
combo_callouts = risk.signal_callouts(snap["snowpack"], snap["precip"], snap["reservoir"])

for b in bullets:
    st.markdown(f"- {b}")

if combo_callouts:
    with st.expander("Why these signals matter together", expanded=True):
        for c in combo_callouts:
            st.markdown(f"- {c}")

st.divider()

# --------------------------------------------------------------------------- #
# Time-series chart with threshold zones
# --------------------------------------------------------------------------- #
st.subheader("Signal history")

CONCERN_THRESHOLDS = {
    "Snowpack": 70,
    "Precip":   70,
    "Reservoir": 50,
}
LINE_COLORS = {
    "Snowpack": "#a5f3fc",
    "Precip":   "#3FB6E1",
    "Reservoir": "#fbbf24",
}

fig = go.Figure()

# Concerning band shading (0 to 70 for snow/precip; layered).
fig.add_hrect(y0=0, y1=50, fillcolor="rgba(220, 38, 38, 0.10)", line_width=0,
              annotation_text="Reservoir concern <50%", annotation_position="bottom right",
              annotation_font=dict(color="#dc2626", size=10))
fig.add_hrect(y0=50, y1=70, fillcolor="rgba(234, 179, 8, 0.08)", line_width=0,
              annotation_text="Snow/Precip concern <70%", annotation_position="bottom right",
              annotation_font=dict(color="#eab308", size=10))

for col, color in LINE_COLORS.items():
    fig.add_trace(go.Scatter(
        x=df["Date"], y=df[col], name=col,
        mode="lines",
        line=dict(width=2.5, color=color),
        hovertemplate=f"<b>{col}</b><br>%{{x|%b %Y}}: %{{y:.0f}}%<extra></extra>",
    ))

fig.update_layout(
    height=420,
    margin=dict(l=10, r=10, t=10, b=10),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(title="% of normal", gridcolor="rgba(255,255,255,0.08)", zerolinecolor="rgba(255,255,255,0.15)"),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(orientation="h", y=1.05, x=0),
    hovermode="x unified",
)
st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------------------------------- #
# Historical comparison — Tier 2
# --------------------------------------------------------------------------- #
st.subheader("Has this happened before?")


def find_similar_period(df: pd.DataFrame, snap: dict, k: int = 6) -> pd.DataFrame:
    """Return the k records most similar to today's signal mix (excluding the
    last 12 months so we surface a genuinely *historical* analogue)."""
    history = df.iloc[:-12].copy()
    target = np.array([snap["snowpack"], snap["precip"], snap["reservoir"]])
    diffs = history[["Snowpack", "Precip", "Reservoir"]].to_numpy() - target
    history["_dist"] = np.linalg.norm(diffs, axis=1)
    return history.nsmallest(k, "_dist").sort_values("Date").reset_index(drop=True)


similar = find_similar_period(df, snap)
if len(similar) == 0:
    st.caption("Not enough history to find an analogue.")
else:
    best = similar.iloc[0]
    followup_idx = df.index[df["Date"] == best["Date"]][0]
    followup = df.iloc[followup_idx : followup_idx + 12]

    st.markdown(
        f"The closest historical analogue is **{best['Date'].strftime('%B %Y')}** "
        f"(snowpack {best['Snowpack']:.0f}%, precip {best['Precip']:.0f}%, "
        f"reservoir {best['Reservoir']:.0f}%). Here's what followed in the 12 months after:"
    )

    fig2 = go.Figure()
    for col, color in LINE_COLORS.items():
        fig2.add_trace(go.Scatter(
            x=followup["Date"], y=followup[col], name=col,
            mode="lines+markers", line=dict(width=2, color=color),
            hovertemplate=f"<b>{col}</b><br>%{{x|%b %Y}}: %{{y:.0f}}%<extra></extra>",
        ))
    fig2.update_layout(
        height=280,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(title="% of normal", gridcolor="rgba(255,255,255,0.08)"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        legend=dict(orientation="h", y=1.1, x=0),
        hovermode="x unified",
    )
    st.plotly_chart(fig2, use_container_width=True)

# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #
st.divider()
st.caption(
    f"Data: H2O Hackathon Scoring API · {len(df)} records · "
    f"latest {snap['date'].strftime('%b %Y')} · source: {source}.  "
    f"Built for the 2026 H2O Hackathon, San Joaquin County."
)
