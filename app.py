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
# Global styling — inject once. Modern type, card aesthetic, accent headers.
# --------------------------------------------------------------------------- #
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, system-ui, sans-serif !important;
    -webkit-font-smoothing: antialiased;
}

/* Tighten the page rhythm + cap line length */
.block-container {
    padding-top: 1.6rem !important;
    padding-bottom: 3rem !important;
    max-width: 1300px;
}

/* Hide the default Streamlit header bar to give us a clean canvas */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { display: none; }
footer { display: none; }
#MainMenu { visibility: hidden; }

/* Section heading treatment with an accent bar */
.ww-section {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 28px 0 14px 0;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #E8EEF4;
}
.ww-section::before {
    content: "";
    display: inline-block;
    width: 4px;
    height: 22px;
    background: linear-gradient(180deg, #3FB6E1, #1e7fa6);
    border-radius: 2px;
}

/* Hero strip at the very top */
.ww-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
    padding: 18px 22px;
    margin-bottom: 18px;
    background: linear-gradient(135deg, rgba(63,182,225,0.10), rgba(26,35,50,0.20));
    border: 1px solid rgba(63,182,225,0.25);
    border-radius: 16px;
    backdrop-filter: blur(8px);
}
.ww-hero h1 {
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 2px 0;
    color: #E8EEF4;
}
.ww-hero p {
    font-size: 14px;
    color: #94a3b8;
    margin: 0;
}

/* Status pill (live / fallback) */
.ww-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.ww-pill-live {
    background: rgba(22,163,74,0.12);
    color: #4ade80;
    border: 1px solid rgba(22,163,74,0.35);
}
.ww-pill-fallback {
    background: rgba(234,179,8,0.10);
    color: #facc15;
    border: 1px solid rgba(234,179,8,0.35);
}
.ww-pill .dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: currentColor;
    box-shadow: 0 0 8px currentColor;
}

/* Signal cards */
.ww-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01));
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 22px 24px;
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
    height: 100%;
}
.ww-card:hover {
    transform: translateY(-2px);
    border-color: rgba(63,182,225,0.35);
    box-shadow: 0 8px 24px -8px rgba(63,182,225,0.20);
}
.ww-card-head {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.5px;
    color: #94a3b8;
    text-transform: uppercase;
}
.ww-card-emoji { font-size: 18px; }
.ww-card-value {
    font-size: 44px;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #E8EEF4;
    line-height: 1.1;
    margin: 8px 0 4px 0;
}
.ww-card-delta {
    font-size: 13px;
    color: #94a3b8;
    margin-bottom: 12px;
}
.ww-badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

/* Sidebar polish */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0E1117, #0a0e14);
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    transition: transform 0.15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    transform: translateX(3px);
}

/* Slider thumb in primary color (already set via theme, just smooth it) */
[data-testid="stSlider"] [role="slider"] {
    transition: transform 0.1s ease;
}
[data-testid="stSlider"] [role="slider"]:hover {
    transform: scale(1.15);
}
</style>
""", unsafe_allow_html=True)


def section_header(title: str) -> None:
    """Render a section heading with the accent bar."""
    st.markdown(f'<div class="ww-section">{title}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Load data first so the sidebar slider knows the date range
# --------------------------------------------------------------------------- #
try:
    df, source = data.load_data()
except Exception as exc:  # network + fallback both failed
    st.error(f"Could not load water data: {exc}")
    st.stop()

# --------------------------------------------------------------------------- #
# Sidebar — mode switcher, date scrubber, provenance
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.title("💧 Water Watch SJ")
    st.caption("Compound water-risk signals for San Joaquin County")

    st.divider()
    mode_label = st.radio(
        "Who are you?",
        ["🌍 Everyone", "🏘️ Citizen", "🌾 Farmer", "👔 Manager"],
        index=0,
        help="Default 'Everyone' is universal language for any reader. Switch to a specific role to see consequences and actions in that role's terms.",
    )
    mode = {
        "🌍 Everyone": "everyone",
        "🏘️ Citizen": "citizen",
        "🌾 Farmer":  "farmer",
        "👔 Manager":  "manager",
    }[mode_label]

    st.divider()
    st.markdown("**📅 Time travel**")
    min_date = df["Date"].iloc[0].to_pydatetime()
    max_date = df["Date"].iloc[-1].to_pydatetime()
    selected_date = st.slider(
        "Pick a month to view",
        min_value=min_date,
        max_value=max_date,
        value=max_date,
        format="MMM YYYY",
        help="Scrub through history to see how the compound risk score moved over time.",
    )
    # Map the selected date back to the nearest record index.
    selected_idx = int((df["Date"] - pd.Timestamp(selected_date)).abs().idxmin())

    st.divider()
    st.markdown(
        "**About the signals**  \n"
        "Snowpack, precipitation, and reservoir levels are each tracked as a "
        "percent of normal. The app counts how many are in their concerning "
        "range and surfaces the *combination* — that's the compound risk."
    )

    st.divider()
    st.markdown(
        f"**📂 Dataset window**  \n"
        f"Official challenge data — {len(df)} monthly records, "
        f"**{df['Date'].iloc[0].strftime('%b %Y')} → {df['Date'].iloc[-1].strftime('%b %Y')}**.  \n"
        f"The hackathon dataset is synthetic and bounded; the most recent record "
        f"is treated as 'now' inside the app."
    )

# --------------------------------------------------------------------------- #
# Compute snapshot + risk for the selected month
# --------------------------------------------------------------------------- #
snap = data.snapshot_at(df, selected_idx)
risk_now = risk.compound_risk(snap["snowpack"], snap["precip"], snap["reservoir"])
is_latest = selected_idx == len(df) - 1

# --------------------------------------------------------------------------- #
# Hero strip — app identity + live/fallback status pill
# --------------------------------------------------------------------------- #
pill_class = "ww-pill-live" if source == "live" else "ww-pill-fallback"
pill_text  = "Live data" if source == "live" else "Bundled snapshot"
st.markdown(f"""
<div class="ww-hero">
    <div>
        <h1>💧 Water Watch SJ</h1>
        <p>Compound water-risk signals for San Joaquin County · 2026 H2O Hackathon</p>
    </div>
    <div class="ww-pill {pill_class}">
        <span class="dot"></span>{pill_text} · {df['Date'].iloc[-1].strftime('%b %Y')}
    </div>
</div>
""", unsafe_allow_html=True)

if source == "fallback":
    st.info(
        "Live API was unreachable, so the app is reading the bundled snapshot. "
        "Numbers are still from the official hackathon dataset, just cached locally.",
        icon="📦",
    )

# --------------------------------------------------------------------------- #
# Compound risk banner — full width, color coded
# --------------------------------------------------------------------------- #
banner_subtitle = (
    f"Compound risk · {snap['date'].strftime('%B %Y')}"
    + (" · latest available" if is_latest else " · historical view")
)
banner_html = f"""
<div style="
    background: linear-gradient(90deg, {risk_now['color']}33, {risk_now['color']}11);
    border-left: 8px solid {risk_now['color']};
    padding: 18px 24px;
    border-radius: 12px;
    margin: 4px 0 18px 0;
">
    <div style="font-size: 13px; letter-spacing: 2px; color: #94a3b8; text-transform: uppercase;">
        {banner_subtitle}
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
# Three signal cards (custom HTML for a modern aesthetic)
# --------------------------------------------------------------------------- #
def signal_card(col, emoji: str, name: str, value: float, delta: float, bands, signal_key: str):
    band = risk.classify(value, bands)
    flagged = risk_now["flags"].get(signal_key, False)
    badge_text = band.label.upper() + (" · CONCERNING" if flagged else "")
    delta_arrow = "↑" if delta > 0 else ("↓" if delta < 0 else "—")
    with col:
        st.markdown(f"""
        <div class="ww-card">
            <div class="ww-card-head">
                <span class="ww-card-emoji">{emoji}</span>
                <span>{name}</span>
            </div>
            <div class="ww-card-value">{value:.0f}<span style="font-size:24px;font-weight:600;color:#94a3b8;">%</span></div>
            <div class="ww-card-delta">{delta_arrow} {abs(delta):.0f}% vs previous month</div>
            <span class="ww-badge" style="
                background: {band.color}22;
                color: {band.color};
                border: 1px solid {band.color};
            ">{badge_text}</span>
        </div>
        """, unsafe_allow_html=True)

c1, c2, c3 = st.columns(3, gap="medium")
signal_card(c1, "❄️", "Snowpack",      snap["snowpack"],  snap["snowpack_delta"],  risk.SNOWPACK_BANDS,  "snowpack")
signal_card(c2, "🌧️", "Precipitation", snap["precip"],    snap["precip_delta"],    risk.PRECIP_BANDS,    "precip")
signal_card(c3, "🏞️", "Reservoir",     snap["reservoir"], snap["reservoir_delta"], risk.RESERVOIR_BANDS, "reservoir")

# --------------------------------------------------------------------------- #
# What this means for you
# --------------------------------------------------------------------------- #
heading_for_mode = {
    "everyone": "What this means",
    "citizen":  "What this means for you",
    "farmer":   "What this means for your farm",
    "manager":  "What this means for your system",
}
section_header(heading_for_mode[mode])

bullets = risk.what_this_means(mode, risk_now)
combo_callouts = risk.signal_callouts(snap["snowpack"], snap["precip"], snap["reservoir"])

for b in bullets:
    st.markdown(f"- {b}")

if combo_callouts:
    with st.expander("Why these signals matter together", expanded=True):
        for c in combo_callouts:
            st.markdown(f"- {c}")

# --------------------------------------------------------------------------- #
# What you can do — actionable tips (mode + severity aware)
# --------------------------------------------------------------------------- #
action_heading_for_mode = {
    "everyone": "What you can do",
    "citizen":  "What you can do",
    "farmer":   "What you can do on your farm",
    "manager":  "What you can do as a water manager",
}
section_header(action_heading_for_mode[mode])
for t in risk.tips(mode, risk_now):
    st.markdown(f"- {t}")
st.caption(
    "Tips scale with the compound-risk level — small actions at CAUTION, "
    "bigger ones at CRITICAL — and are tailored to your selected role."
)

st.divider()

# --------------------------------------------------------------------------- #
# Time-series chart with threshold zones + selected-date marker
# --------------------------------------------------------------------------- #
section_header("Signal history")

LINE_COLORS = {
    "Snowpack":  "#a5f3fc",
    "Precip":    "#3FB6E1",
    "Reservoir": "#fbbf24",
}

fig = go.Figure()

# Concerning band shading (layered).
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

# Vertical marker for the selected month — uses add_shape so it works on
# datetime axes across plotly versions.
sel_x = snap["date"]
fig.add_shape(
    type="line", x0=sel_x, x1=sel_x, y0=0, y1=1, xref="x", yref="paper",
    line=dict(color="#E8EEF4", width=1.5, dash="dash"),
)
fig.add_annotation(
    x=sel_x, y=1.02, xref="x", yref="paper",
    text=f"▼ {snap['date'].strftime('%b %Y')}",
    showarrow=False, font=dict(color="#E8EEF4", size=11),
)

fig.update_layout(
    height=420,
    margin=dict(l=10, r=10, t=30, b=10),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(title="% of normal", gridcolor="rgba(255,255,255,0.08)", zerolinecolor="rgba(255,255,255,0.15)"),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(orientation="h", y=1.08, x=0),
    hovermode="x unified",
)
st.plotly_chart(fig, width="stretch")

# --------------------------------------------------------------------------- #
# Historical comparison — Tier 2
# --------------------------------------------------------------------------- #
section_header("Has this happened before?")


def find_similar_period(df: pd.DataFrame, snap: dict, exclude_idx: int, k: int = 6) -> pd.DataFrame:
    """Records most similar to the snapshot, excluding ±6 months around the
    snapshot itself so the analogue is genuinely *other* time."""
    mask = (df.index < exclude_idx - 6) | (df.index > exclude_idx + 6)
    history = df.loc[mask].copy()
    if history.empty:
        return history
    target = np.array([snap["snowpack"], snap["precip"], snap["reservoir"]])
    diffs = history[["Snowpack", "Precip", "Reservoir"]].to_numpy() - target
    history["_dist"] = np.linalg.norm(diffs, axis=1)
    return history.nsmallest(k, "_dist").sort_values("Date").reset_index(drop=True)


similar = find_similar_period(df, snap, exclude_idx=snap["idx"])
if similar.empty:
    st.caption("Not enough history to find an analogue.")
else:
    best = similar.iloc[0]
    followup_pos = int(df.index[df["Date"] == best["Date"]][0])
    followup = df.iloc[followup_pos : followup_pos + 12]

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
    st.plotly_chart(fig2, width="stretch")

# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #
st.divider()
st.caption(
    f"Data: H2O Hackathon Scoring API · {len(df)} monthly records · "
    f"window {df['Date'].iloc[0].strftime('%b %Y')}–{df['Date'].iloc[-1].strftime('%b %Y')} · "
    f"source: {source}.  "
    f"Built for the 2026 H2O Hackathon, San Joaquin County."
)
