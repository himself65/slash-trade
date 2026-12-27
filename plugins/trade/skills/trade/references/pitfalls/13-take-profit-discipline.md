---
type: Trading Pitfall
title: Take-profit discipline beats target-price obsession (in volatile tapes)
description: In manipulator/high-vol names, book 60-70% of expected move and close short legs at +50% credit instead of holding for full target.
severity: MEDIUM
appliesTo: volatile-tape, exit
tags: [take-profit, discipline, mechanical-exit]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

## Take-profit discipline beats target-price obsession

In manipulator/high-vol names, **book 60–70% of expected move** rather than waiting for full target. The marginal last 30% of expected move is rarely worth the hold-time risk.

**Why it matters**: APP case (May 2026): after the Q1 print the stock spiked from $469 to ~$500 after hours, then was back at $476–478 during the call the same evening. Holding out for the last few dollars of the spike meant giving most of it back.

**How to apply**:
- For trades held days-to-weeks: book at 60–70% of expected move
- For credit spreads / Jade Lizards: close short legs at +50% of max credit (mechanical Tasty rule)
- For long premium: scale out — 1/3 at +50%, 1/3 at +100%, 1/3 trail with stop
- Never wait for theoretical max profit on event-driven structures

Reference: `../ticker/app-2026-05.md` — the after-hours spike to ~$500 that faded within the evening, and the +50%-of-credit close rule for the Jade Lizard.
