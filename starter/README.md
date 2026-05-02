# Starter Templates

Three pre-built shapes. **Pick one based on the prompt** after your 8:30am triage.

| Template | Use if the prompt is... | Examples |
|---------|------------------------|----------|
| [`app.py`](app.py) | **Calculator / risk-tier.** User enters info → app computes a result → shows tier + chart + recommendation. | "Help homeowner check well risk", "Drought-readiness scorer", "Water footprint calculator" |
| [`app_tracker.py`](app_tracker.py) | **Tracker / log.** User logs entries over time → app shows history + totals + trends. | "Track household water use", "Log conservation actions", "Daily readings journal" |
| [`app_dashboard.py`](app_dashboard.py) | **Dashboard / explorer.** Load a dataset → sidebar filters → multiple views via tabs. | "County reservoir overview", "Compare wells across SJ County", "Multi-site water-quality dashboard" |

## On hackathon day

After triage (~8:55am), pick one and copy it as `app.py` in your working folder:

```bash
cp -r starter may2
cd may2

# pick ONE based on prompt shape:
mv app.py app_calculator_template.py    # save the original
mv app_tracker.py app.py                # OR: mv app_dashboard.py app.py

# delete the unused alternates
rm app_dashboard.py app_calculator_template.py  # adjust as needed

streamlit run app.py
```

Or simpler: pick which template fits, delete the other two, rename the one you want to `app.py`.

## All three templates already include

- `st.set_page_config` with 💧 emoji
- Title + caption
- `st.metric` cards in columns
- An `st.expander` for the About / methodology section
- Comments marking what to CHANGE
- The dark water-blue theme (via `.streamlit/config.toml`)

## What you still need to add on the day

- Real data load (delete placeholder, uncomment the right loader)
- Real input labels and ranges
- Real calculation / logic
- Real chart with your column names
- The takeaway sentence

## If the prompt is none of these shapes

Stick with `app.py` (calculator) — the page setup, layout, and metrics block transfer to almost any product app. Only the middle (compute logic) changes.
