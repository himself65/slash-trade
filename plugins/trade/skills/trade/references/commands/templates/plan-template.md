---
type: Trade Plan
title: "{TICKER}: wait for {the trigger in a few words}"
description: One-line verdict, with the date of the read.
ticker: TICKER
x-trade-status: waiting
x-trade-lean: bullish | bearish | neutral
x-trade-read-at: YYYY-MM-DDTHH:MM:SS-05:00
x-trade-lapses: YYYY-MM-DD
x-trade-triggers:
  - {"name": "breakout", "when": "close_above", "level": 100, "min_volume": 5000000}
  - {"name": "retest", "when": "hold", "zone": [92, 94]}
x-trade-invalidation:
  - {"name": "range low", "when": "close_below", "level": 88.5}
tags: [plan, ticker]
generated: { by: "<tool>/<model>", at: "YYYY-MM-DDTHH:MM:SSZ" }
---

# {TICKER}: wait for {trigger}

**Verdict on {date}:** one sentence. **Price at the read:** {price}, {session}.

## If it triggers

| Trigger | Structure | Maximum entry price | Exit |
|---|---|---|---|
| breakout | {expiry and strikes, or "decide then"} | {limit, fees included} | {target and time stop} |

## Why

- The two or three facts the call rests on, each with its date.
- Bull-conviction count: {n}/8.
- Next dated event: {earnings, macro print}.

## History

- YYYY-MM-DD: written.
