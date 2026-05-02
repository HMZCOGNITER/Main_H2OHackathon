# Water Watch SJ — presentation prep

You are explaining to water experts. They will know more about the field than you do.
That is fine. Your job is not to out-expert them. Your job is to be **clear**, **honest about
the limits**, and **confident in the one specific thing you built.**

---

## The 90-second pitch (memorize the structure, not the words)

1. **Problem.** "California water managers used to forecast supply from one signal: snowpack.
   That stopped working when warmer storms started dropping rain instead of snow."
2. **Thesis.** "The real risk now is *compound failure* — when snowpack, precipitation, AND
   reservoirs are all in trouble at the same time. No public-facing app shows that combination."
3. **Build.** "Water Watch SJ pulls live data from the official hackathon API, classifies each
   signal against the threshold tables in the prompt, and surfaces the *count* of signals in their
   concerning range. Zero is STABLE. Three is CRITICAL."
4. **Three personas.** "A citizen reads bills and restrictions. A farmer reads allocations. A
   manager reads contingency plans. Same data, three different decisions — we built a language
   layer so each one sees the recommendation in their terms."
5. **The 'future' piece.** "We don't claim a real forecast. We find the closest historical
   analogue — the past month whose signal mix looks most like today — and show what happened
   in the 12 months after. Honest pattern-matching beats a black-box model on a 5-hour build."

---

## Hard questions — answers

**Q. "Why your thresholds? Real water managers use different cutoffs."**
> The thresholds come directly from the official hackathon rubric (snowpack <70% concerning,
> precip <70% concerning, reservoir <50% concern). We could tune them per-reservoir or
> per-season, and that's the obvious v2.

**Q. "Why count the signals equally? A bad snowpack is worse than one dry month."**
> Fair. We kept it equal-weighted because compound risk is easier to explain to a citizen as a
> count than as a weighted score. A weighted version is a one-line change in `risk.py`.

**Q. "Where's groundwater? That's most of California's actual supply."**
> Not in the dataset the hackathon gave us. SGMA monitoring data would be the natural next
> signal — four signals starts looking like the kind of composite index real water managers use.

**Q. "Is this a forecast?"**
> No, on purpose. We use a nearest-neighbor lookup over (snowpack, precip, reservoir) and show
> you the historical analogue we matched against. The benefit: you can *argue* with the analogue.
> A regression line hides the data.

**Q. "Why Streamlit? Why this stack?"**
> Five hours, a Python team, free public hosting, single repo deploys. Every other choice would
> have bought less time on the signal logic — which is the actual project.

**Q. "Reservoir is at 72%. That's healthy. Why is the app showing CAUTION?"**
> Walk them through it: snowpack is 65%, which is below the 70% concerning line in the rubric.
> That's one of three signals concerning, which is exactly what CAUTION is designed to flag —
> *one bad signal is worth watching even when the others look fine right now.*

**Q. "How is this different from a regular dashboard?"**
> The compound-risk score is a *decision*, not a display. The bullet list under each level
> changes the recommended action: at STABLE you defer maintenance, at CAUTION you pre-position
> drought messaging, at CRITICAL you declare a local water emergency. We collapse three numbers
> into one recommendation per persona.

**Q. "What's your error rate / confidence interval?"**
> No held-out test set, so I can't give you a number with a straight face. The qualitative
> check we ran is that historical California drought years (like 2014–15) do trip CRITICAL on
> this app — which is the right answer.

**Q. "Today is May 2026 but your app shows December 2025 as 'now.' Why is the data stale?"**
> The official hackathon API gives a fixed synthetic dataset of 120 monthly records that ends
> in December 2025. It's the canonical challenge data — there are no 2026 records on the
> source. We treat the most recent record as "now" inside the app and label the dataset window
> in the sidebar and the footer so it's clear what range we're working with. If the API ever
> extended past December 2025, the app would automatically pick up the new records on the next
> 10-minute cache refresh.

**Q. "Walk me through the code."**
> Three modules. `data.py` fetches the API, caches the result for 10 minutes, falls back to a
> local snapshot if the API is down. `risk.py` is the threshold tables, the band classification,
> and the mode-aware language. `app.py` is the UI — banner, three cards, history chart, the
> historical-analogue lookup. About 270 lines total. Each module is explainable in 30 seconds.

---

## When you don't know the answer

Don't bluff. Use this template:

> "That's outside what we modeled. Here's what we **did** model: [restate the one thing you can
> defend in one sentence]. If we had more time, the way to bring [their concern] in would be
> [one concrete next step]."

Real examples:
- *"What about Delta outflow?"* → "Outside our dataset. We modeled the three signals the
  hackathon API provides. The way to bring it in would be the CDEC outflow series as a fourth
  signal."
- *"How would you validate this?"* → "We didn't have time for a held-out evaluation. The
  rigorous version would be: hold out the last two years of data, see whether the compound-risk
  classification on those years matches what actually happened with allocations and restrictions."

---

## Three rules under pressure

1. **Slow down.** Re-state the question in your own words before answering. Buys five seconds
   and confirms you heard right. *"So you're asking how we'd handle…"*
2. **Name the scope.** "Within the dataset we were given" is a perfectly good limit. Stay
   inside it. Don't speculate beyond it.
3. **Pivot to the build.** If stuck, walk through the code: fetch → classify → count →
   translate. Architecture is something you definitely know.

---

## What you control

You don't control how much they know. You control:
- That you've **rehearsed** the 90-second pitch out loud at least three times.
- That you can **point to** every number on screen and explain where it came from.
- That you **don't bluff.** Saying "outside what we modeled" calmly is more credible than
  guessing.

Judges score collaboration, professionalism, and clarity — not whether you out-knowledged a
hydrologist. Three of you on stage, each one explaining one piece, beats one person trying to
own everything.
