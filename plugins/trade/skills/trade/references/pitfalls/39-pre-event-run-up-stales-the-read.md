---
type: Trading Pitfall
title: A run-up into the print makes the pre-print read stale — re-run it before entry, re-measure the implied move from the new spot, and never sell premium on the side the drift points at
description: When a name moves a large share of its event implied move in the one to three sessions before a print, the read written before that move is out of date. Re-run the graded-metric and flow checks, re-strike from the current spot, and do not sell the wing the drift is moving toward.
severity: HIGH
appliesTo: earnings, event-trades, premium-selling, credit-spread, structure-selection
tags: [pre-event-drift, run-up, stale-read, re-run-gate, event-implied-move, short-call-spread, information-leakage]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

## A run-up into the print makes the pre-print read stale

**Severity: HIGH (a read written two sessions before the print issued a short-call spread; the stock then gained 18.7% before the numbers and 22.8% after them, which put that spread at max loss)**

A pre-print read is written against one spot, one implied move and one set of flows. If the stock then covers a large part of the implied move *before* the event, all three inputs have changed. Strikes picked as "+13% OTM" are now near the money. The event implied move, priced off the old spot, overstates the cushion. The drift may also carry information: a peer read-through, or positioning by better-informed holders. Entering the old plan on the new tape ignores all of that.

**Why it matters**: plans get written days before the print and then executed mechanically on the day. The plan usually carries a re-strike rule ("keep the short leg ≥ spot +11%"), but a re-strike only moves the strikes. It does not ask whether the thesis still holds. When the drift runs *toward* the wing being sold, the market has already started voting against the structure.

**Concrete case (APP, 3Q26 print on 2026-11-04 AMC)**: the read was written at the 11/2 close of 228.85. Event implied move was ±14.75%, IVR 83. The read assumed the print would confirm the market's margin fear. The plan was a "sell the upside" short-call spread (11/6 255/265, breakeven +12.8%) with a re-strike rule for entry on 11/4.
- **Drift**: 11/3 +7.3%, 11/4 +10.7% → close 271.75. That is **+18.7% in two sessions, 1.27× the event implied move**, all in the direction of the short strikes. The read was not re-run.
- **Print**: revenue +4.8% vs the guide high-end, adj. EBITDA margin up QoQ (the metric the market feared), and the next-quarter guide midpoint +5.9% vs consensus.
- **After hours**: 271.75 → 344.24 high → 333.80 at 20:00 ET (+22.8%). The original strikes, and any re-strike at +11% from 11/4 spot, finished deep in the money.

**How to apply**:

1. **Measure the drift against the event move.** On entry day compute `drift = (spot_now − spot_at_read) / spot_at_read` and divide it by the event implied move at the time of the read. A ratio at or above **0.5** (half the implied move already realized) means the read is stale and you must re-run it before entering.
2. **Re-run the read, not just the strikes.** Re-check the graded metric ([pitfall 38](38-graded-metric-follows-the-regime.md)), the post-drift options flow and dark pool, and any news or peer print that explains the move. If nothing explains it, treat it as information you don't have, not as noise.
3. **Never sell the wing the drift points at.** After an up-drift ≥ 0.5× the implied move, no short calls or call credit spreads into the print. After a down-drift of the same size, no short puts. Selling the other wing as a spread is still allowed if the re-run supports it ([Core Principle 4](../../SKILL.md)).
4. **Re-measure the implied move from the new spot.** The event straddle has to be re-priced at the current spot. Quote the breakeven as a % of the *current* spot, and say how much of the original move has already been realized.
5. **Skipping is a valid output.** If the re-run can't be done before the entry window, the default is no trade. Missing an event is cheap; entering a stale plan is not.

**Cross-references**:
- [Pitfall 38](38-graded-metric-follows-the-regime.md) — the graded metric can clear as well as confirm the fear; the drift is often the first sign of which way it went
- [Pitfall 40](40-small-sample-event-tail-asymmetry.md) — the small-sample reaction history that made the short-call wing look safe in the case above
- [Pitfall 20](20-post-earnings-momentum-vs-fade.md) — the same fundamentals + flow alignment, read before the print instead of after it
- [Pitfall 4](04-flip-on-invalidation.md) — a re-run that contradicts the plan is an invalidation; flip or stand aside
