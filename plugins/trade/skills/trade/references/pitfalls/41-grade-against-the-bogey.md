---
type: Trading Pitfall
title: Grade a print against the buy-side bogey, not sell-side consensus — and re-base any "Street" figure on the last company guide before measuring a guide raise
description: The same number can beat consensus and miss the bogey, and the stock follows the bogey. Before calling a print a beat or a miss, name the bar (bogey with its source, or "bar unknown"), check every consensus figure against the company's last guide range, and split a guide raise into flow-through of the quarter's beat plus genuinely new forward surprise.
severity: HIGH
appliesTo: earnings, post-earnings, fundamentals, guidance, saas-metrics
tags: [bogey, whisper, consensus, stale-consensus, guide-flow-through, net-new-arr, scorecard-metric, beat-and-raise, adjusted-metrics]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

## Grade a print against the buy-side bogey, not sell-side consensus

**Severity: HIGH (a grade against consensus alone calls a beat-and-raise "clean" and cannot explain a −10% after-hours move)**

Sell-side consensus is a trailing average of published models (Core Principle 7). The buy side trades against its own bar, the **bogey** (whisper): the number holders need to see on the metric the stock is graded on ([pitfall 38](38-graded-metric-follows-the-regime.md)). For a name that beats every quarter, the bogey sits above consensus by about the size of the usual beat. A print between the two beats consensus and misses the bogey, so the headline says "beat" while the stock falls.

**Why it matters**: three errors follow from grading against the wrong bar, and they stack.

1. **The sign flips.** The same reported number can be a beat against consensus and a miss against the bogey. Calling it a beat sets up a fade or dip-buy thesis against the actual verdict.
2. **Stale consensus inflates guide raises.** Aggregated "Street" figures lag guidance changes. If the Street full-year number sits *below the company's previous guide range*, it is stale, and measuring the new guide against it can double the apparent raise.
3. **Flow-through is mistaken for new demand.** Raising the full-year guide by about the amount of the quarter's beat says nothing about the rest of the year. Only the remainder is new forward information.

**Concrete case (RBRK, FQ3 FY27, 2026-11-30 AMC)**: revenue beat company guidance by 7%, EPS was more than 3× consensus, and every guided metric was raised. The stock closed +3.4% (cyber peers +8–12% that day) and traded −10% after hours, inside the ~12–14% implied move.
- **Graded metric**: net new subscription ARR, about $118M (derived from reported quarter-end ARR). That **beat sell-side consensus comfortably**, so a consensus-only grade says "beat" and stops there.
- **Stale baseline**: an aggregated "Street" full-year ARR figure sat below the company's previous guide range, and measured against it the raise looked more than twice its real size. Against the previous guide midpoint the raise was **$19.5M (~1%)**, and most of that was the Q3 beat flowing through. The new forward surprise was a few million dollars.
- **Implied slowdown**: the new full-year guide implied Q4 net new ARR of $120–124M, against $115M a year earlier, or +4–8% growth after +35% in Q2 and +25% in Q3.
- **Adjusted metrics pointed the same way**: migration-adjusted net new cloud ARR growth slowed from 20% to 17% (the headline figure was +1% because of migrations), and growth normalized for material-rights revenue slowed from 43% to 40%.
- **The grade**: the size of the raise and the implied slowdown both come from reported numbers and guidance, and both say the print was weaker than its headline. A buy-side bar above consensus would fit the after-hours drop, but with no sourced figure the bar line reads "bar unknown".

**How to apply**:

1. **Write the bar line before grading.** For the scorecard metric, write: *"Bar = bogey X (source); consensus Y; company guide Z."* If no bogey is available, write *"bar unknown, grading against consensus only"* and lower the confidence of any beat or miss verdict. Unusual Whales' earnings feed carries consensus only, never a whisper. If the user has not supplied a bogey, do not stop: finish the analysis on the "bar unknown" line and ask for one in the closing question. After a print, report the number against consensus and the company guide, call the beat or miss provisional until the bogey is known, and do not build a fade or dip-buy call on it alone. When the user supplies it, re-grade and say what changed.
2. **No bogey on hand → estimate the floor from the name's own beat history.** A company that has beaten its own guide by ~$X for several quarters has trained the buy side to expect about consensus + X. Label this as an estimate and never present it as the bogey.
3. **Re-base every "Street" figure on the last company guide.** If a consensus number sits outside the company's most recent guide range, it is stale. Measure raises against the previous guide midpoint, not against that number.
4. **Split every guide raise into flow-through and new surprise.** `new forward surprise = guide raise − actual beat in the reported quarter`. A raise that only passes the beat through scores 0 for "new information / guide raise" in the bull-conviction count ([`../strategies.md`](../strategies.md)).
5. **Compute the implied next quarter.** `implied Q(n+1) = new full-year guide − year-to-date actual`. Compare it with the same quarter a year earlier to get the growth rate the guide implies. A raised full year can still imply a sharp slowdown in the remaining quarter.
6. **Use the company's adjusted metric when a mechanical effect distorts the headline** (migrations, one-time license or material-rights revenue, hardware mix). Compare it with the prior quarter's *adjusted* figure.
7. **Log pre-announced seasonality as a dated signpost.** When a deck gives next year's split of a metric by half (for example 38% H1 / 62% H2), a light H1 print is already disclosed. Grade it against that split, not against a flat year-over-year line.

**Cross-references**:
- [Pitfall 38](38-graded-metric-follows-the-regime.md): which metric the tape grades. This rule adds which bar it is graded against
- [Pitfall 8](08-priced-in-not-binary.md), [pitfall 5](05-priced-in-percentage.md): "priced in" is a percentage, and the bogey is where most of it sits
- [Pitfall 29](29-second-derivative-not-level.md): level, direction and acceleration. Implied next-quarter growth is the acceleration read
- [Pitfall 20](20-post-earnings-momentum-vs-fade.md), [pitfall 10](10-t-plus-1-reverse-drift.md): what the post-print tape does once the grade is known
- [`../stock-evidence-framework.md`](../stock-evidence-framework.md) Pillar C: the scorecard metric with consensus, guide and whisper
