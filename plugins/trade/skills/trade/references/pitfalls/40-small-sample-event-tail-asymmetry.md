---
type: Trading Pitfall
title: A handful of earnings reactions cannot show tail asymmetry — "both breaches were on the downside" out of four prints is a coin flip, not a reason to sell the other wing
description: Before calling one wing of an event "safe" from the name's past reactions, count the breaches of the implied move, not the prints. With two breaches the chance both land on the same side under a symmetric distribution is 50%; you need many more breaches and a stated mechanism before the history can justify selling one side.
severity: HIGH
appliesTo: earnings, event-trades, premium-selling, credit-spread, event-vrp
tags: [small-sample, tail-asymmetry, event-vrp, earnings-history, base-rate, binomial, one-sided-premium-selling]
generated: { by: "project:slash-trade", at: "2026-11-05T00:00:00Z" }
---

## A handful of earnings reactions cannot show tail asymmetry

**Severity: HIGH (a one-sided premium sale built on four prints of history met a +22.8% reaction on the side the history called safe)**

Event-VRP history is a useful check: line up each print's front-expiry implied move against the T+1 realized move ([pitfall 36](36-ivr-ranks-vol-vrp-prices-it.md) applied to events). It is easy to go one step further and read *direction* out of the breaches: "the tails were all on the downside, so sell the upside". That step needs far more data than a typical lookback has. What decides it is the number of **breaches**, not the number of prints, and breaches are rare by construction.

**Why it matters**: under a symmetric distribution each breach is a coin flip on its side. With *k* breaches, the chance they all land on one side is `2 × 0.5^k`: **100% at k = 1, 50% at k = 2, 25% at k = 3, 12.5% at k = 4.** A typical four-to-eight-print history has two or three breaches, so "all on one side" is what pure chance produces half or a quarter of the time. Selling the "quiet" wing on that evidence is selling the tail you happened not to observe.

**Concrete case (APP, 3Q26 print on 2026-11-04)**: the last four prints had front-expiry implied moves of ±9.4 / ±12.4 / ±10.1 / ±10.6% against T+1 moves of +0.7 / **−19.7** / +6.4 / **−19.7%**. Both breaches were on the downside, and the largest up-move was +6.4%. The pre-print read concluded "tails only on the downside → sell the upside" and issued a short-call spread with a +12.8% breakeven. That conclusion rested on k = 2, a 50% event under symmetry. The print went +22.8% after hours.

**How to apply**:

1. **Count breaches, not prints.** For each past print, record the front-expiry implied move and the T+1 close-to-close move, then mark the breaches (`|move| > implied`). Report *k* and the side split.
2. **Compute the null.** Write down `P(all k breaches on one side | symmetric) = 2 × 0.5^k`, or the binomial tail for a split like 5–1. If it is above **~10%**, the history says nothing about direction, and the reply must say so.
3. **Demand a mechanism, not just a count.** A real asymmetry has a reason that persists: a guide policy that always lands low, a structural short base, an index event on one side. If the only evidence is the count, treat both wings as live.
4. **Size the quiet wing as if it will print.** Without a significant asymmetry, a one-sided credit structure carries the full tail on the unsold side. Price it at the event implied move, or at the name's largest historical reaction if that is bigger, and check the result against the event budget ([pitfall 31](31-daily-loss-limit-drawdown-governor.md)).
5. **Extend the lookback before concluding.** Pull 8–12 prints where the data exists. If earlier prints sit in a different regime ([pitfall 38](38-graded-metric-follows-the-regime.md)), say so rather than pooling them silently.

**Cross-references**:
- [Pitfall 33](33-denominator-before-framing.md) — the same failure on a corpus: a confident conclusion drawn from a sample too small to carry it
- [Pitfall 36](36-ivr-ranks-vol-vrp-prices-it.md) — event VRP tells you whether the *size* of the move is mispriced; this rule limits what it can say about *direction*
- [Pitfall 39](39-pre-event-run-up-stales-the-read.md) — in the case above, the pre-print drift was the fresher and stronger signal, and it pointed the other way
- [Pitfall 24](24-capped-upside-vs-bull-conviction.md) — the asymmetry axis; a one-sided sale needs evidence for the asymmetry it assumes
