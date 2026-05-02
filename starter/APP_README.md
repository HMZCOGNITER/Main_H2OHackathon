# 💧 California Water Early Warning

Translates raw water-data feeds into a plain-English risk and action alert — **past, present, and future**.

## Who it's for

- **Water Expert** — see SWE / storage / runoff signals with technical framing and SGMA-aware recommendations.
- **Farmer** — practical irrigation guidance: when runoff may shift, when to top off groundwater, what the summer looks like.
- **Concerned Citizen** — plain-language status of California's water-timing risk and what to do about it.

## What it does

1. **Fetches** a JSON water-data feed from a URL (a preset or one you paste).
2. **Extracts** key signals: snowpack, reservoir level, precipitation, temperature, streamflow, groundwater.
3. **Tells a 3-part story**:
   - **📜 Past** — recent trends per signal + a one-line summary per signal ("Snowpack: trending down").
   - **⚡ Present** — current values, a 0–100 risk score, and a persona-aware plain-English alert + actions.
   - **🔮 Future** — linear projection of each signal 60 days forward + a Summer Outlook tag (Abundant / Normal / Tight / Severe shortage risk) + persona-aware narrative.
4. **Reframes** every alert and action for the selected persona and language (English / Español).

## How to run

```bash
# 1. Activate the venv (from the repo root)
source .venv/bin/activate

# 2. Install dependencies (one-time)
pip install -r requirements.txt

# 3. Run the app
streamlit run starter/app.py
```

The app opens at <http://localhost:8501>.

## Features

- **Past / Present / Future** narrative — same data, three time horizons.
- **Persona selector** — Water Expert / Farmer / Concerned Citizen.
- **Bilingual** — English / Español toggle in the sidebar; every visible string flips at once.
- **Transparent rule-based scoring** — no black box. The "How this works" expander shows every threshold.
- **Linear projection** — extrapolates each signal's recent slope 60 days forward; the summer outlook is computed from the projected values.
- **Resilient JSON parsing** — handles list payloads, `{data: [...]}`, `{results: [...]}`, and falls back to `pd.json_normalize` for nested JSON.
- **Light water-themed theme** — white-to-blue gradient background, calm and professional.

## Risk logic (Present tab)

| Rule | Trigger | Points |
|---|---|---|
| Low snowpack | `snowpack_pct < 70` | +20 |
| Capture-risk | `reservoir_pct > 85` | +20 |
| Early-melt risk | `temperature > 70°F` | +15 |
| Flood/release risk | `precipitation > 2.0 in` **and** `reservoir_pct > 85` | +20 |
| Summer-shortage compound | `snowpack_pct < 70` **and** `temperature > 70°F` | +25 |

**Tiers:** `< 34` Low · `34–66` Moderate · `> 66` High. Score capped at 100.

## Future projection (Future tab)

For each signal with a date column and ≥ 2 numeric points, the app computes the slope of the **last 30 points** via `np.polyfit` and extends it **60 days forward**.

The **summer outlook** is then derived from the projected values:

- **Abundant** — projected snowpack > 90% AND reservoir healthy.
- **Normal** — within typical ranges.
- **Tight** — projected snowpack < 60% OR (warm + low reservoir).
- **Severe shortage risk** — projected snowpack < 40% AND projected temp > 75°F.

## Configuring API presets

Edit [`starter/presets.json`](presets.json):

```json
{
  "presets": [
    { "name": "CDEC snowpack", "url": "https://..." },
    { "name": "USBR reservoir", "url": "https://..." }
  ]
}
```

The dropdown in the sidebar pulls from this file. A "Custom..." option lets you paste any URL.

## Limitations

- **Rule-based, not ML.** Thresholds are reasonable defaults for California, not site-calibrated.
- **Linear projection.** Real water-system behavior is non-linear (snowmelt curves, monsoon onset). The projection is a directional indicator, not a forecast.
- **JSON shape assumptions.** The app handles common shapes (list / `data` / `results` / nested), but exotic schemas may need column renaming via the `ALIASES` dict at the top of `app.py`.
