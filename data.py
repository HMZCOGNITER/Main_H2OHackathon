"""H2O Hackathon dataset loader.

Pulls live JSON from the hackathon scoring API. Falls back to a local snapshot
if the network is unavailable so the demo never goes blank in front of judges.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

API_URL = "https://scoringapi.h2ohackathon.org/Challenge/json"
FALLBACK_PATH = Path(__file__).parent / "data" / "fallback.json"

NUMERIC_COLS = ["Snowpack", "Precip", "Reservoir"]


@st.cache_data(ttl=600, show_spinner="Fetching latest water signals…")
def load_data() -> tuple[pd.DataFrame, str]:
    """Return (dataframe, source_label).

    source_label is "live" if the API responded, "fallback" if we used the
    bundled snapshot. The UI surfaces this so the demo is honest about freshness.
    """
    source = "live"
    try:
        resp = requests.get(API_URL, timeout=8)
        resp.raise_for_status()
        records = resp.json()
    except (requests.RequestException, ValueError):
        source = "fallback"
        records = json.loads(FALLBACK_PATH.read_text())

    df = pd.DataFrame(records)
    df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%y")
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_values("Date").reset_index(drop=True)
    return df, source


def snapshot_at(df: pd.DataFrame, idx: int) -> dict:
    """Record at index idx plus deltas vs the previous record."""
    idx = max(0, min(idx, len(df) - 1))
    row = df.iloc[idx]
    prev = df.iloc[max(idx - 1, 0)]
    return {
        "idx": idx,
        "date": row["Date"],
        "snowpack": float(row["Snowpack"]),
        "precip": float(row["Precip"]),
        "reservoir": float(row["Reservoir"]),
        "snowpack_delta": float(row["Snowpack"] - prev["Snowpack"]),
        "precip_delta": float(row["Precip"] - prev["Precip"]),
        "reservoir_delta": float(row["Reservoir"] - prev["Reservoir"]),
    }


def latest_snapshot(df: pd.DataFrame) -> dict:
    """Most recent record plus deltas vs the previous record."""
    return snapshot_at(df, len(df) - 1)
