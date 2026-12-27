---
type: Trading Pitfall
title: Recognize "manipulator-tape" names — sell premium, don't buy direction
description: High-IV pump-dump names (APP, MSTR, COIN, PLTR) oscillate faster than conviction; sell premium and scalp proxies instead of buying calls.
severity: HIGH
appliesTo: high-vol, single-name
tags: [manipulator, premium-selling, scalping]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

## Recognize "manipulator-tape" names — sell premium, don't buy direction

Some high-IV names trade with heavy market-maker / large-trader pump-dump patterns. Frequent ±3% intraday swings without news, $10–20 AH wicks on thin liquidity, and programmatic algo selling on specific keywords. **For these names, premium-selling and oscillation-scalping outperform directional buying.**

**Why it matters**: A correct directional thesis can still lose money in a manipulator tape because the price oscillates faster than your conviction window. Buying calls in these names is paying for vol that will be harvested by the next pump-dump cycle.

**How to apply**:
- Tickers that fit the pattern (initial list, expand over time): APP, MSTR, COIN, PLTR, DJT, TSLA (occasional)
- Default structure, with no directional edge: Iron Condor or Bull Put Spread (sell premium). A Jade Lizard only with no dated event before expiry, because its put is uncovered ([Core Principle 4](../../SKILL.md))
- Pair with: scalp leveraged proxy (APPX for APP, MSTU for MSTR, etc.) on the oscillation
- **Avoid**: Long-dated call buying — vol will be harvested out from under you

Reference: `../ticker/app-2026-05.md` — APP earnings: the event IV favored the premium seller, while the stock spiked to ~$500 after hours and was back at $476–478 during the call, so a correct bullish read paid a directional buyer little.
