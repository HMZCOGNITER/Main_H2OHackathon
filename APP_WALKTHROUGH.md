# Water Watch SJ — what every part is and what to say

This is a top-to-bottom tour of the app. For each piece on screen: **what it is**, **the exact
line to say** when you point at it, and **what to say if a judge asks a follow-up.**

Read it once cold. Then open the app and walk through it OUT LOUD, saying the lines. Three reps
and you'll own it.

---

## The 15-second opener (before you click anything)

> "This is Water Watch SJ. It's a water-risk app for San Joaquin County, but really for
> anyone trying to understand California's water situation. Most water apps show you one
> number — 'we're in a drought, level 2.' Mine looks at three signals at once — snowpack,
> rainfall, and reservoirs — and explains what their combination means in plain English.
> By default it speaks to everyone, but you can switch into a citizen, farmer, or city
> water manager view if you want it framed for your specific role."

Now start clicking through.

---

## 1. The big colored banner at the top

**WHAT IT IS:** The "compound risk" panel. The number on the left (0–3) is how many of the
three signals are currently in their concerning range. The color and label (STABLE / CAUTION /
WARNING / CRITICAL) come from that count.

**POINT AT IT AND SAY:**
> "This is the compound risk score. Today, one of three signals is in its concerning range,
> so we're at CAUTION. If two were bad it'd be WARNING; if all three were bad it'd be
> CRITICAL — that's a big red banner saying 'declare a water emergency.'"

**IF A JUDGE ASKS:** *"Why do you count signals equally? A bad snowpack is worse than a dry
month."* → Use the prepared answer in [PRESENTATION_PREP.md](PRESENTATION_PREP.md): equal
count is for explainability; weighted is a one-line change.

---

## 2. The three small cards (Snowpack / Precipitation / Reservoir)

**WHAT IT IS:** Each card shows one signal: the current % of normal, the change since the
previous month, and a colored badge ranking it on the official rubric scale (Excellent →
Concerning).

**POINT AT IT AND SAY:**
> "These are the three signals. Snowpack at 65 percent — that's below the 70-percent line, so
> it's flagged as concerning. Rainfall is normal, reservoirs are healthy. The CAUTION level
> on the banner is being driven entirely by the snowpack."

**IF ASKED WHAT THE COLORS MEAN:**
> "Cyan / green is healthy ranges. Yellow is 'watch' ranges. Red is concerning. The exact
> cutoffs come straight from the rubric in the hackathon prompt."

---

## 3. "What this means for you" / "...for your farm" / "...for your system"

**WHAT IT IS:** Plain-language consequences of the current risk level, written for the
selected mode (citizen / farmer / manager).

**POINT AT IT AND SAY:**
> "This is the part that's different from a regular dashboard. Instead of just showing the
> numbers, the app translates them into specific consequences in plain language. By default
> the language is universal — written for anyone — so the app is welcoming first."

**THEN SWITCH MODES:** "Watch what happens when I flip to Farmer mode" → click 🌾 Farmer in
the sidebar → the bullets re-write themselves to talk about allocation cuts and irrigation.

> "Same data, totally different language. The default is for everyone, but the personas are
> there if you want it framed in *your* terms — citizen, farmer, or water manager. That's the
> *audience-specific* part of the brief, without locking anyone out."

---

## 4. "Why these signals matter together" (the small expandable section)

**WHAT IT IS:** Combo-aware callouts that only appear when specific signal combinations occur
(like "snowpack low but reservoirs high" or "lots of rain but no snow").

**POINT AT IT AND SAY:**
> "This is the compound-risk thesis in action. Right now reservoirs look healthy on their own
> — but the snowpack is low. That combination is dangerous, because reservoirs in summer get
> their water from snow melt. So even though the reservoir number looks fine *today*, the app
> warns you the water that's *coming* won't be there. That's the kind of thinking the
> hackathon prompt is asking for."

---

## 5. "What you can do" (the action bullets)

**WHAT IT IS:** Verb-led, specific actions tailored to the selected mode and the current risk
level. Small actions at CAUTION, escalating to bigger ones at CRITICAL.

**POINT AT IT AND SAY:**
> "An awareness app isn't useful if it leaves people stuck. So this section gives them
> something concrete to do — and the actions scale with the urgency. At CAUTION I'm telling
> citizens to cut shower time by two minutes. At CRITICAL I'm telling them to store
> emergency water and check on rural neighbors with private wells."

**SELLING POINT:** Awareness → understanding → action. The full loop.

---

## 6. The big chart ("Signal history")

**WHAT IT IS:** Plotly time-series of all three signals over the last 10 years, with the
concerning ranges shaded red and yellow. The dashed vertical line marks the month you've
selected with the slider.

**POINT AT IT AND SAY:**
> "This is the past — every monthly reading from January 2016 through December 2025. The
> shaded yellow band is the 'concerning' zone for snowpack and rainfall, the red band is the
> concerning zone for reservoirs. You can see California's last big drought right around 2014
> and 2015 in the data, and the wet recovery that followed."

**IF ASKED ABOUT 2026 DATA:**
> "The hackathon API gives us a fixed dataset that ends December 2025. We treat the latest
> record as 'now' inside the app, and the dataset window is labeled in the sidebar."

---

## 7. "Has this happened before?" (historical analogue)

**WHAT IT IS:** A nearest-neighbor lookup. The app finds the past month whose signal mix
looks most like the currently selected month, and shows the 12 months that followed it.

**POINT AT IT AND SAY:**
> "This is our 'future' piece. We're not pretending to forecast — instead, we ask 'when did
> the past look most like today?' and we show what happened next. Right now the closest
> match is X month — and here's the 12 months that followed."
>
> "It's pattern-matching, not prediction — and that's the honest version of what a 5-hour
> hackathon team can build with synthetic data."

---

## 8. Sidebar — Mode switcher

**WHAT TO SAY (when you switch modes during the demo):**
> "Watch the consequences and the action tips re-write. Citizen → Farmer → Manager. Same
> three numbers up top, three different stories underneath."

---

## 9. Sidebar — Time-travel slider

**WHAT IT IS:** Pick any month from 2016 to 2025. The whole app updates — banner, cards,
language, chart marker.

**WHAT TO SAY:**
> "This is for the 'past' piece. I can scrub all the way back to early 2014 — that's the
> peak of California's last big drought. Watch what happens to the banner."
>
> *[Drag slider to early 2014.]* "Snowpack at 25 percent. Rainfall at 50 percent. Reservoir
> at 65 percent. Two of three signals concerning — WARNING. That's the historical record
> validating the framework."

---

## 10. Sidebar — Dataset window

**WHAT IT IS:** A note that explicitly tells the user: 120 monthly records, Jan 2016 through
Dec 2025, official hackathon dataset, synthetic.

**WHAT TO SAY:** Don't actively call this out unless asked — but if a judge questions data
freshness, point to it: *"The data window is labeled right there. We're not hiding it."*

---

## 11. Footer

**WHAT IT IS:** Attribution — data source, record count, window, source (live vs fallback),
hackathon credit.

**WHAT TO SAY:** Don't mention unless asked. It's there for transparency, not for the demo.

---

## The closing line (after the walkthrough)

> "Three signals, four risk levels, three audiences. The whole app is about turning numbers
> into a *decision*. That's what we'd want any 14-year-old in San Joaquin County — or any
> water manager — to actually be able to do with this data."

Then stop talking. Let the judges ask questions.

---

## If you blank — fallback lines

- **If you forget what you're pointing at:** "Let me back up" → re-state the 15-second opener.
- **If you forget a number:** "The exact cutoffs are in the rubric the hackathon gave us — we
  used those directly."
- **If you forget how a feature works:** "We can dig into the code if you want — it's three
  small Python files." (Then open `risk.py` and show the threshold tables.)

---

## Three things you should know cold by demo time

1. **The compound risk count formula.** "Snowpack below 70, precip below 70, reservoir below 50.
   Count how many. Zero is STABLE; three is CRITICAL."
2. **The three modes.** Citizen / Farmer / Manager — bills, allocations, contingency plans.
3. **The historical analogue is pattern-matching, not forecasting.** Memorize that exact phrase.
   It pre-empts the "is this real prediction?" question.

If you can recite those three things smoothly, you can present this app to anyone.
