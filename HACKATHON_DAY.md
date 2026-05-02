# Hackathon Day — Saturday May 2, 2026

> Phone-readable reference. If you're reading this on the day, breathe.

---

## TONIGHT (May 1, after 10pm)

- Pack laptop bag NOW: laptop, charger, mouse if used, water bottle, pen, notebook/paper, snacks, jacket (Stockton AC).
- Two alarms: 6:30 + 6:35 AM.
- **Do not build anything else tonight.** Diminishing returns. Sleep > one more rep.
- Phone fully charged. AirPods if you need music for focus.
- In bed by 11pm. You need 7+ hours for sharp morning thinking.

---

## SCHEDULE

| Time | What |
|------|------|
| 6:30am | Wake, eat, shower |
| 7:00am | Leave home (account for traffic to Stockton) |
| 7:50am | Arrive: **2707 Transworld Dr, Stockton CA 95206** |
| 8:00am | Set up laptop, find team, plug in, open VSCode |
| ~8:30am | **Theme + data revealed** |
| 8:30 – 9:00am | **TRIAGE — no code** |
| 9:00am – 1:00pm | **Build (4 hours)** |
| 1:00 – 2:00pm | **Polish + practice demo** |
| 2:00pm | **Code freeze. Table-demo round begins.** |
| 3-5pm-ish | If you make finalists: stage demo |
| ~5-6pm | Awards |

---

## 8:30AM TRIAGE PROTOCOL (do not skip)

When the prompt drops, **do not write a single line of code for 30 minutes.**

### Read the prompt three times. Write on paper:

1. **Who is the user?** (Homeowner? Farmer? Student? Manager?)
2. **What is the input?** (Their data? An upload? A form?)
3. **What is the output?** (A number? A chart? A recommendation? An alert?)
4. **What SJ County water issue does this tie to?** (Delta? Drought? Wells? Floods? Conservation?)

### Look at the data. Write on paper:

- Format: JSON / Sheets URL / xlsx?
- Shape: how many rows? how many columns?
- Columns: what does each one mean? what are the units?
- Date range (if time-series)
- Anything weird: missing values, outliers, sentinels (`--`, `-999`, etc.)

### Sketch 3 different app angles on paper. Pick one that:

- **Can finish in 4 hours** (be honest)
- **Has a clear 60-second pitch**
- **Uses the data meaningfully** (judges notice if it doesn't)

### Commit. After 9:00am, no more brainstorming.

---

## BUILD ORDER (9am – 1pm)

| Hour | Goal | If you're behind, cut |
|------|------|----------------------|
| **9-10am** | Get *something* on screen — load data, render one number or chart | Cut features, not the basics |
| **10-11am** | Build the core feature (the one thing the app actually does) | Cut second feature ideas |
| **11am-12pm** | Build a second feature OR polish first deeply | Cut the second feature, polish more |
| **12-1pm** | Polish — text, layout, edge cases, theme, metric cards | Cut polish if a bug remains |

### Hard rule: **No new features after 1pm.** Polish only.

---

## STARTER TEMPLATE

Path: [starter/](starter/)

On the day:
```bash
cp -r starter may2
cd may2
streamlit run app.py
```

Then customize. Saves ~30 min of plumbing.

---

## STREAMLIT CHEATSHEET

```python
import streamlit as st

# ALWAYS FIRST
st.set_page_config(page_title="...", page_icon="💧", layout="centered")

# HEADERS
st.title("...")
st.subheader("...")
st.caption("small grey text")

# LAYOUT
col1, col2 = st.columns(2)
with col1:
    x = st.number_input("Label", min_value=0, max_value=100, value=50, step=1)

# METRICS (use these — they look great)
m1, m2, m3 = st.columns(3)
m1.metric("Title", "Value", delta="+5%", help="tooltip")

# INPUTS
st.text_input("Label")
st.number_input("Label", min_value=0, max_value=100, value=50)
st.slider("Label", 0, 100, 50)
st.selectbox("Label", ["a", "b", "c"])
st.button("Click me")
st.date_input("Label")

# CHARTS (built-in — easiest)
st.line_chart(df.set_index("date")["column"])
st.bar_chart(df.set_index("category")["column"])
st.area_chart(...)

# TABLES
st.dataframe(df)              # interactive table
st.table(df.head())           # static

# ALERTS (use for color-coded messages)
st.success("Good")     # green
st.info("Neutral")     # blue
st.warning("Caution")  # yellow
st.error("Bad")        # red

# ORGANIZATION
with st.expander("How this works"):
    st.write("Methodology details here")

tab1, tab2 = st.tabs(["Forecast", "About"])
with tab1:
    st.write("...")

# SIDEBAR (good for inputs/filters)
with st.sidebar:
    horizon = st.slider("Months", 3, 18, 12)

# DIVIDER
st.divider()

# MARKDOWN (Streamlit renders it)
st.write("**bold** *italic* `code`")
```

---

## PANDAS CHEATSHEET

```python
import pandas as pd
import json

# LOADING DATA — three variants
df = pd.DataFrame(json.load(open("file.json"))["key_name"])  # JSON list-of-dicts
df = pd.read_csv("https://docs.google.com/spreadsheets/d/SHEET_ID/export?format=csv")  # Google Sheets
df = pd.read_excel("file.xlsx")  # xlsx
df = pd.read_csv("file.csv", thousands=",")  # CSV with comma-formatted numbers

# DATES
df["date"] = pd.to_datetime(df["date"])

# SELECTION
df["column"]                      # one column → Series
df[["a", "b"]]                    # multiple columns → DataFrame
df.iloc[0]                        # first row
df.iloc[-1]                       # last row
df.iloc[-12:]                     # last 12 rows
df["col"].tail(12)                # last 12 values of one col

# AGGREGATION
df["col"].mean()                  # average
df["col"].sum()                   # total
df["col"].max(), df["col"].min()  # extremes
df["col"].quantile(0.9)           # 90th percentile

# GROUPBY (HUGE)
df.groupby("category")["value"].mean()
df.groupby(df["date"].dt.year)["value"].mean()  # group by year
df.groupby(df["date"].dt.month)["value"].mean()  # group by month

# FILTERING
df[df["col"] > 100]
df[df["col"].isin(["a", "b"])]

# DROP MISSING
df.dropna(subset=["col"])

# RENAME
df = df.rename(columns={"old": "new"})

# SORT
df.sort_values("date")
```

---

## COMMON APP SHAPES (pre-loaded mental templates)

### Calculator (e.g. water footprint, drought-readiness, savings)
- Inputs (number_input, slider) → compute → metric cards + a chart of context

### Tracker (e.g. usage log, incident log, sightings)
- Form (text_input, number_input, date_input) → append to `st.session_state.entries` → table + chart

### Dashboard (e.g. monitor wells, reservoirs, water quality)
- Sidebar filters (selectbox, date range) → filter df → multiple charts/metrics

### Alert (e.g. flood warning, contamination alert)
- Inputs → check threshold → conditional `st.error` / `st.warning` + recommended actions

---

## SESSION STATE (for trackers)

```python
if "entries" not in st.session_state:
    st.session_state.entries = []

with st.form("log"):
    val = st.number_input("Reading")
    if st.form_submit_button("Add"):
        st.session_state.entries.append({"value": val, "ts": pd.Timestamp.now()})

if st.session_state.entries:
    log_df = pd.DataFrame(st.session_state.entries)
    st.dataframe(log_df)
    st.line_chart(log_df.set_index("ts")["value"])
```

---

## DEMO PITCH (60 seconds, table round)

**Memorize this template. Fill it in after build is done.**

> *"This is **[APP NAME]**. It helps **[USER]** **[DO X]** with **[INPUT]**. The headline number is **[HEADLINE]**. Watch — when I change **[THIS INPUT]**, the result becomes **[NEW RESULT]**. The way it works is **[ONE-SENTENCE METHODOLOGY]**."*

### Rules
- **First 10 seconds:** name + user + what it does. Nothing else.
- **Live interaction at 30 seconds:** drag a slider, click a button, type something. Show the app is alive.
- **One memorable number** somewhere in the pitch.
- **No tech stack mentions** unless asked.
- **Don't apologize.** Don't say "we didn't have time to..." in the opener.

---

## Q&A PREP — 5 questions you'll get

| Question | Sketch of strong answer |
|----------|------------------------|
| **What's the takeaway in one sentence?** | Headline number, specific user, specific action. Pre-write this. |
| **Who would actually use this?** | Concrete user (not "stakeholders") + concrete decision. |
| **How does it work?** | One-sentence methodology. Don't get technical unless asked. |
| **What's the biggest weakness?** | Own one honestly. Say what you'd add with more time. **Acknowledging weakness wins points; defending it loses them.** |
| **Could I just look at the data and get the same answer?** | "You'd see X, but our app does Y on top — interactive, conditioned on user state, computes the trade-off." |

---

## WHAT NOT TO DO ON THE DAY

- ❌ Skip the 30-min triage
- ❌ Try a new library you've never used
- ❌ Add features after 1pm
- ❌ Pull an all-nighter the night before (you didn't, good)
- ❌ Apologize in your demo
- ❌ Read off your screen during the pitch
- ❌ Lead with the tech stack
- ❌ Use jargon (Monte Carlo, Bayesian, p-value) — judges may not know it
- ❌ Spend 30 min on a custom CSS rabbit hole
- ❌ Build a database / auth / file uploader unless explicitly required
- ❌ Make an architecture diagram for a simple app

---

## EMERGENCY COMMANDS

```bash
# Activate venv (every new terminal)
source /Users/hamzah/Documents/Hamzah_H2OHackathon/.venv/bin/activate

# Run streamlit
streamlit run mock_hackathon/app.py
streamlit run starter/app.py
streamlit run may2/app.py

# Stop streamlit
# Ctrl+C in the terminal where it's running

# Install something missing
pip install package_name

# If streamlit hangs, kill all
pkill -f streamlit

# Quick git checkpoint (during the build, every hour-ish)
git add . && git commit -m "checkpoint"

# Push to GitHub when ready (on the day, after creating public repo)
git remote add origin https://github.com/YOURUSER/REPONAME.git
git branch -M main
git push -u origin main
```

---

## LAST-MILE REMINDERS

- **Save often.** VSCode auto-saves; commit every hour.
- **Streamlit auto-reloads** when you save `app.py`. No restart needed.
- **If you break something irreversibly,** `git checkout app.py` reverts to last commit.
- **The data file is small** — fits in pandas memory easily. No optimization needed.
- **Headline beats depth.** A clear, specific number wins over five vague metrics.
- **You only need ONE interaction** (one slider or button) to look "live" in a demo.

---

## YOU'VE GOT THIS

- Your venv works. ✅
- Streamlit + pandas + numpy + altair installed. ✅
- You've built one full app already (the mock). ✅
- You know the demo structure. ✅
- You know what to do at 8:30am. ✅

Now sleep.
