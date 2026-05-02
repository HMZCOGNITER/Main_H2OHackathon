# Plan: Streamlit starter for the H2O Hackathon (CA water + probability)

## Context

You have a week before the H2O Hackathon. You've never used Streamlit, you have solid Python basics, and the hackathon is about California water with a probability angle on water levels. Goal: get you fluent enough in Streamlit to ship a working, demo-able app, and give you a real-data, real-probability scaffold you can extend during the event.

You answered "help me pick" on the project angle, so this plan compares the three options before settling on a recommendation.

**Important constraint (from you):** the hackathon organizers will hand out the dataset themselves as CSV or JSON. So *during the hackathon* the data layer is just `pd.read_csv` or `pd.read_json` against a path. No API client. No upload UI. No schema-guessing layer. When they hand you the file, you drop it into `data/`, look at the columns, and edit one function in `data.py` to match. That's the whole story. This week, we practice on a CDEC snapshot CSV so you're fluent in pandas + Streamlit by the time it counts.

Python 3.14 is on the system. Streamlit officially supports up to 3.13 well; 3.14 *should* work but has occasional ecosystem rough edges. The plan uses **Python 3.12** in the venv to avoid surprises.

---

## Part 0 — Warm-up app (do this first, ~30 min)

Before touching the hackathon project, build this tiny task-tracker. It's deliberately unrelated to water/probability so you focus on Streamlit mechanics. ~50 lines, hits every concept you'll need: widgets, forms, layout, tabs, `session_state`, charts, metrics.

**Setup:**
```
mkdir -p ~/code/streamlit-test
python3.12 -m venv ~/code/streamlit-test/.venv
source ~/code/streamlit-test/.venv/bin/activate
pip install streamlit pandas
```
(If `python3.12` isn't installed, `brew install python@3.12` first. System has 3.14 which can have ecosystem rough edges.)

**`~/code/streamlit-test/app.py`:**
```python
import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Tasks", page_icon="✅", layout="wide")

if "tasks" not in st.session_state:
    st.session_state.tasks = []

st.title("Tasks")

with st.sidebar:
    st.header("Add task")
    with st.form("add", clear_on_submit=True):
        title = st.text_input("Title")
        priority = st.selectbox("Priority", ["Low", "Medium", "High"])
        submitted = st.form_submit_button("Add")
        if submitted and title:
            st.session_state.tasks.append({
                "title": title,
                "priority": priority,
                "done": False,
                "created": datetime.now(),
            })

tab_list, tab_stats = st.tabs(["List", "Stats"])

with tab_list:
    if not st.session_state.tasks:
        st.info("No tasks yet. Add one in the sidebar.")
    for i, task in enumerate(st.session_state.tasks):
        cols = st.columns([0.08, 0.6, 0.2, 0.12])
        done = cols[0].checkbox("done", value=task["done"], key=f"done_{i}", label_visibility="collapsed")
        st.session_state.tasks[i]["done"] = done
        cols[1].markdown(f"~~{task['title']}~~" if done else task["title"])
        cols[2].caption(task["priority"])
        if cols[3].button("✕", key=f"del_{i}"):
            st.session_state.tasks.pop(i)
            st.rerun()

with tab_stats:
    if not st.session_state.tasks:
        st.info("Add tasks to see stats.")
    else:
        df = pd.DataFrame(st.session_state.tasks)
        a, b, c = st.columns(3)
        a.metric("Total", len(df))
        b.metric("Done", int(df["done"].sum()))
        c.metric("Open", int((~df["done"]).sum()))
        st.subheader("By priority")
        st.bar_chart(df.groupby("priority").size())
```

**Run it:** `streamlit run app.py` — opens at localhost:8501.

**What to play with after it works:**
1. Add a task. Note the sidebar form + `clear_on_submit`.
2. Check a box. Switch tabs. Notice the box stays checked — that's `session_state`.
3. Refresh the browser — tasks vanish (session state is per-session, not persistent). This is the key Streamlit gotcha.
4. Open the **Stats** tab — see how a DataFrame becomes a chart in one line.
5. Edit `app.py` and save — Streamlit auto-reloads (top-right "Always rerun").

**What you've now touched:** `set_page_config`, `session_state` init pattern, `sidebar`, `form` + `form_submit_button` + `clear_on_submit`, `text_input`, `selectbox`, `tabs`, `columns` with custom widths, `checkbox` with `key` (essential for per-row state), `markdown` formatting, `caption`, `button`, `metric`, `bar_chart` from a grouped DataFrame, and `st.rerun()`. That's ~80% of what you'll use in the hackathon.

What's *not* in this app, that you'll meet later: `@st.cache_data`, `st.file_uploader` (skipped per your call), `st.altair_chart` for fancier visuals, `st.slider` and `st.number_input`. Easy additions when needed.

---

## Part 1 — Streamlit fundamentals you actually need

You don't need to learn all of Streamlit. These are the load-bearing concepts:

1. **The re-run model**: every widget interaction re-executes the script top to bottom. Your code must be idempotent.
2. **Widgets return values**: `name = st.text_input("Name")` — `name` is just a string, no callbacks needed.
3. **`st.session_state`**: dict-like store that survives re-runs *for one user*. Use it for anything stateful (uploaded file, simulation results, user choices).
4. **`@st.cache_data` vs `@st.cache_resource`**: `cache_data` for serializable returns (DataFrames, JSON); `cache_resource` for things you load once globally (models, DB connections, big API clients).
5. **Layout primitives**: `st.columns`, `st.tabs`, `st.sidebar`, `st.expander`, `st.container`. Master these four and you can lay out almost any dashboard.
6. **Charts**: `st.line_chart` / `st.area_chart` for fast defaults; drop to `st.altair_chart` or `st.plotly_chart` when you want control.
7. **Forms**: `st.form` batches widget changes so the script only re-runs on submit — useful when you have many sliders.
8. **Deploy**: free hosting at [share.streamlit.io](https://share.streamlit.io) via a public GitHub repo. Takes ~5 minutes.

---

## Part 2 — Three water + probability angles compared

### Option A — Reservoir Monte Carlo (recommended)
**The pitch:** Pick a CA reservoir (e.g. Shasta, Oroville, Folsom). Pull historical inflow/outflow/storage from CDEC. Fit simple distributions to monthly inflow. Run N=10,000 simulations of the next 6–12 months under different demand assumptions. Output: probability the reservoir drops below a critical threshold (e.g. dead pool) by date X, plus a fan chart of possible trajectories.
- **Probability story:** sampling from empirical or fitted distributions, Monte Carlo integration, percentile bands.
- **Visuals:** fan chart with P10/P50/P90 bands — *very* demo-friendly.
- **Streamlit fit:** sliders for "demand multiplier", "dry-year assumption", reservoir picker. Real-time recompute is satisfying.
- **Effort:** Medium. The hardest part is wrangling CDEC data, not the probability.
- **Data:** CDEC reservoir storage + inflow sensors (free, public, historical going back decades).

### Option B — Bayesian drought risk dashboard
**The pitch:** Prior on next-year drought severity (from historical base rate). As precipitation and snowpack data come in through the wet season, update the posterior. Show how the probability of a severe drought year shifts in real time.
- **Probability story:** Bayes' rule, conjugate priors or simple grid approximation. More mathematically elegant.
- **Visuals:** prior vs posterior densities, probability gauge. Less flashy.
- **Streamlit fit:** good — sliders for prior strength, observed snowpack inputs.
- **Effort:** Medium. Needs you to think carefully about likelihood functions.
- **Risk:** "drought" is a fuzzy outcome variable; you'll spend time defining it.

### Option C — Flood return periods
**The pitch:** Pull historical peak streamflow for a CA river (USGS data). Fit a Generalized Extreme Value distribution. Compute the probability of a 100-year / 500-year flood, and what flow level corresponds to a given return period.
- **Probability story:** extreme value theory — clean, classic hydrology.
- **Visuals:** return period curve, exceedance probability plot. Looks academic.
- **Streamlit fit:** decent — picker for river/gauge, slider for return period.
- **Effort:** Low–medium on the stats; medium on data wrangling.
- **Risk:** feels less urgent for a "California water levels" framing — drought matters more than floods to most CA judges right now.

### Recommendation: **Option A (Reservoir Monte Carlo)**
Reasons:
1. Most aligned with "CA water levels" — reservoirs *are* water levels.
2. Best visual payoff (fan chart) for a 5-minute demo.
3. Probability story is intuitive even to non-technical judges ("we ran 10,000 possible futures").
4. CDEC has clean, real, historical data you can pull live.
5. Easiest to extend with more reservoirs, climate scenarios, or policy levers as stretch goals.

The rest of the plan assumes Option A. If you pick B or C after reading this, the project structure is the same; only the model layer changes.

---

## Part 3 — The starter app I'll build for you

A single-file Streamlit app at `~/code/h2o-hackathon/app.py` plus a small `data.py` and `model.py`. Single file would be fine for a hackathon, but splitting these three keeps each readable and lets you swap pieces without re-reading 500 lines.

**`app.py` — UI**
- Sidebar:
  - Reservoir picker (Shasta / Oroville / Folsom / Trinity / Don Pedro to start)
  - Forecast horizon slider (3–18 months)
  - Demand multiplier slider (0.7×–1.3× of historical average)
  - "Dry year" toggle (sample inflow only from below-median historical years)
  - "Run simulation" button (inside a `st.form` so sliders don't re-run the whole sim on every drag)
- Main area, three tabs:
  - **Forecast**: fan chart (P10 / P50 / P90 storage trajectories), plus a bold readout: "P(below critical threshold by [date]) = XX%"
  - **Historical**: line chart of actual storage for the picked reservoir, plus inflow histogram
  - **About**: short writeup of the method (you'll edit this for the demo)

**`data.py` — dead-simple loader**
- One cached function `load_data() -> pd.DataFrame` that reads from a hardcoded path like `data/hackathon.csv` (or `.json`) and returns a tidy DataFrame with columns `[date, level, inflow, outflow]` (whichever apply).
- The body is essentially `pd.read_csv(...)` plus a few lines that rename / parse dates. On hackathon day, you open the organizers' file, look at it for 30 seconds, and edit those few lines. That's it.
- Cached with `@st.cache_data` so the file isn't re-read on every widget interaction.
- During practice this week, the path points at `data/practice/shasta.csv`. On hackathon day, you swap that one line.

**`model.py` — Monte Carlo**
- `simulate(historical_inflow, horizon_months, demand_multiplier, n_sims=10_000, dry_year=False) -> np.ndarray` of shape `(n_sims, horizon_months)`.
- Inflow sampled from empirical historical monthly distribution (preserves seasonality). Optional: bootstrap from below-median years if `dry_year=True`.
- Mass balance: `storage[t+1] = storage[t] + inflow[t] - outflow[t]`, clipped at reservoir capacity.
- `prob_below_threshold(sims, threshold_af) -> float` returns the fraction of paths that ever cross below the threshold.

**`requirements.txt`**
```
streamlit==1.40.*
pandas
numpy
requests
altair
```

---

## Part 4 — Practice data this week

Organizers will hand you the real dataset on the day. For *practice this week* we just need one realistic CSV to develop against.

Grab a **CDEC snapshot** for Shasta and save it as `data/practice/shasta.csv`: go to `cdec.water.ca.gov/reservoir.html`, pick Shasta, pick any 5-year range, export CSV. Daily storage/inflow/outflow. That's enough.

When the hackathon starts: drop their file into `data/`, edit the path + column names in `data.py`, done. The probability/model layer doesn't care.

Other CA water data sources worth mentioning in your demo's "About" tab (not used at runtime):
- **USGS Water Data** — `waterservices.usgs.gov` — streamflow gauges.
- **NIDIS Drought.gov** — drought indices.
- **CA DWR Open Data Portal** — `data.cnra.ca.gov`.

---

## Part 5 — Suggested 1-week timeline

| Day | Goal |
|---|---|
| 1 (today) | Project scaffolded, venv working, blank Streamlit app running locally. Read the Streamlit "main concepts" page end to end. |
| 2 | Drop the CDEC snapshot CSV into `data/practice/`. Wire `data.py` to read it. Render the historical tab. |
| 3 | Get Monte Carlo running and rendering the fan chart on the practice data. |
| 4 | Polish: sidebar controls, threshold readout, About tab text. |
| 5 | Deploy to Streamlit Community Cloud. Test on someone else's machine and on your phone. |
| 6 | Stretch goals (see below). Practice the demo verbally. |
| 7 | Hackathon. Drop in their file, edit the column names in `data.py`, demo. |

---

## Part 6 — Files to be created

```
~/code/h2o-hackathon/
├── .venv/                    # Python 3.12 virtualenv
├── .gitignore
├── README.md
├── requirements.txt
├── app.py                    # Streamlit UI
├── data.py                   # one-line CSV/JSON loader (edit on hackathon day)
├── model.py                  # Monte Carlo simulator
└── data/
    └── practice/             # files for development this week
        └── shasta.csv        # CDEC snapshot (download manually)
```

No reuse possible — this is a greenfield project. Nothing in `~/code` (`gittok`, `infradeployment`) or `~/PycharmProjects` is related.

---

## Part 7 — Stretch goals (if you finish early)

- **Multi-reservoir comparison**: side-by-side P(below threshold) across 5 reservoirs.
- **Climate scenario toggle**: scale historical inflow by a "climate adjustment" slider (e.g. −20% to simulate a warmer/drier future).
- **Policy lever**: let the user set monthly outflow targets and see how P(shortage) responds. This is the part hackathon judges will love — it turns a forecast into a decision tool.
- **Snowpack predictor**: use April 1 snowpack to condition the inflow distribution (well-known correlation). Adds a real probabilistic conditioning story.

---

## Part 8 — Verification (how you'll know each piece works)

- **Streamlit installed correctly:** `streamlit hello` runs and opens a demo at localhost:8501.
- **Starter app runs:** `streamlit run app.py` shows the sidebar + tabs with no errors. Empty/placeholder content is fine on day 1.
- **Loader works:** `python -c "from data import load_data; print(load_data().head())"` returns a DataFrame with the expected columns.
- **Monte Carlo works:** `python -c "from model import simulate; import numpy as np; print(simulate(np.random.lognormal(8, 0.5, 240), 12, 1.0).shape)"` prints `(10000, 12)`.
- **Probability output is sane:** P(below threshold) should be near 0 when threshold is far below current storage, and near 1 when threshold is near capacity — sanity check with extreme inputs.
- **Deployment works:** the Streamlit Cloud URL loads on your phone.

---

## Open question

You picked "Help me pick" — once you've read Part 2, do you want to go with Option A (Monte Carlo, my recommendation), or pivot to B or C? If you confirm A, I'll execute this plan as-is. If you pick B or C, the structure stays the same and only `model.py` changes.
