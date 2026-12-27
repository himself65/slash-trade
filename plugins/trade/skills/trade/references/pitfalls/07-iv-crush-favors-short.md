---
type: Trading Pitfall
title: IV crush benefits SHORT premium structures, not long ones
description: High IV Rank (>70) favors selling premium; long premium can lose even when direction is right because IV crush kills vega.
severity: HIGH
appliesTo: earnings, high-iv
tags: [iv-crush, vega, structure-selection]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

## IV crush benefits SHORT premium structures, not long ones

High IV Rank (>70) favors **selling** premium (credit spreads, iron condors, and short puts where [Core Principle 4](../../SKILL.md) allows one). It hurts long vega (outright long options, long straddles), even if direction is right. A debit vertical is close to vega-neutral, so IV crush costs it little.

**Why it matters**: A long put at IV 95% with IV crush to 50% can lose money even on a correct bearish call. Direction right + structure wrong = loss.

**How to apply**:
- High IV Rank + directional view → credit structures come first, after the VRP check in [pitfall 36](36-ivr-ranks-vol-vrp-prices-it.md)
- Buy outright long options only when IV is low OR directional conviction is very high
- Always ask: "Does my structure benefit from or suffer from IV crush?"
- Pre-earnings IV >100% → no outright long options through the print, unless the bull-conviction count is ≥ 4 and the P/L matrix selects one. Then state the expected IV-crush loss in dollars and size on the full premium.

Reference: `../ticker/app-2026-05.md` — IV Rank 50% pre-earnings + 150% on 5/8 weeklies → a Jade Lizard is paid by the IV crush instead of paying for it. Its short put went through a print, which now needs the user to ask for it or want the shares ([Core Principle 4](../../SKILL.md)).

**Cross-reference**: [Pitfall 37](37-iv-floor-with-catalyst-is-a-ramp-trade.md) — the ramp *before* the print is the other half of this rule; a long-vega position built at an IV floor is converted into a spread at T−1 so that this rule, not the crush, is what it meets on the print.
