---
type: Framework
title: SPX 0DTE Framework — pick a structure, plan the exit, review the day
description: "How to plan, manage and review same-day SPX options (0DTE / 末日期权): what a 245-day test supports and rejects, the pre-trade gate, the check that a scheduled event moves the index at all, structure choice by view, the exit clock, the minute-level news check, the post-mortem order, and the output card. The test found no mechanical edge in any fixed butterfly, exit rule or GEX strike."
tags: [spx, spxw, 0dte, butterfly, expiry-day, intraday, gex, exit-rules, post-mortem]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-29T21:55:00Z" }
---

# SPX 0DTE Framework

Use this for any same-day SPX / SPXW options question: a plan before entry, a decision while the trade is on, or a review after the close (末日期权, 0DTE, 日内 butterfly, 末日复盘). For QQQ or SPY 0DTE the process carries over, but the numbers below do not, and those options are American-style and settle in shares.

**Start from this fact:** in the test below, no fixed 0DTE recipe had a measurable edge. A trade needs its own reason why price should be at a given level at a given time. The structure, the exit rule and the GEX map only decide how that reason pays.

**This file replaces the multi-day gates for same-day SPX, SPY and QQQ options.** The bull-conviction count, the +10% to +50% P/L matrix, the five-pillar table and the IV Rank check were built for single stocks held for days. Read literally, the matrix rejects every butterfly. Use §2 and the settlement lines in §7 instead. Defined risk, the source line, verdict first, quantified legs and the rule on missing data still apply. A position that lasts past today's close goes back to the normal gates.

---

## 1. What the test supports

Sample: 245 sessions, 2026-01-02 to 2026-12-23. SPXW same-day minute prices on a 10-point strike grid (Unusual Whales). A butterfly here has wings 20 points either side of its centre, bought at 10:50 ET. The index had a median close near 7,400, so 10 points is about 0.14%. At another index level, convert distances to a percentage or to straddles before comparing. "Return" is total profit over total premium, with 0.15 points of slippage per side on a butterfly and 0.05 on a single leg. Square brackets are 95% intervals, resampled by trade.

| Claim | Result | Use |
|---|---|---|
| A call butterfly at a fixed distance from spot makes money | Held to settlement: spot −3% [−19, +13], +20 points −3% [−21, +14], +30 points −3% [−23, +17], +40 points +3% [−24, +30]. The median trade lost 100% at every distance | **No edge.** The price is about fair, so the centre needs a reason |
| Taking profit early beats holding a butterfly | Five exits (settlement, 14:30, 15:44, 2× cost, scaling out in thirds) all landed within about 15 percentage points of each other, and none was reliably positive | **Exits change the win rate, not the average.** Selling at 2× won 42–55% of the time, holding won 23–38% |
| The largest GEX strike pulls the close to it (largest total open-interest gamma, all expiries, within 45 points of spot) | SPX closed within 10 points of it on 20% of days. The mirror-image strike on the other side of spot: 23%. Spot at 10:50: 27% | **Reject as a way to pick the centre** |
| GEX says how far price can travel | Median 13:30–15:45 range after the lowest third of prior-day net gamma: 33 points. Highest third: 19 points. Cutoffs this year: below −12,000 and above +25,000, as `call_gamma + put_gamma` from UW `/api/stock/SPX/greek-exposure` | **Use it for distance and width**, never for direction |
| Buying a late single leg is a cheap lottery ticket | 15 points out of the money, bought between 14:00 and 15:45 and held: 7–12% won. Without the best 5 of 245 days, calls returned −52% and puts −32% | **A few days carry everything.** One ticket, sized to lose all of it |
| A 2× take-profit improves a single leg | 10 points out of the money: the win rate rose to 31–42% from 15–26%. The average result was worse at all five entry times | **Comfort, not edge** |
| Holding a centred butterfly through the last 15 minutes pays | From 15:44 to settlement: average 0% [−5, +5]. 17% of them lost more than half | **Unpaid risk**, unless the close itself is the trade |

Typical size of what is left in the day:

| From | Median ATM straddle | Median move to the close | 90th percentile |
|---|---|---|---|
| 10:00 | 31 | | |
| 11:00 | 25 | | |
| 12:00 | 22 | | |
| 13:00 | 18 | | |
| 14:00 | 15 | | |
| 15:00 | 11 | | |
| 15:44 | 7 | 6 | 17 |
| 15:50 | | 4.5 | 13 |

A quiet afternoon does not make the close safe. On the 52 days when 13:30–15:44 stayed inside 15 points, the last 15 minutes still moved more than 8 points one day in ten.

**Limits of the test.** One year and one volatility regime. Prices are last trades, not bid and ask. SPX is derived from SPY and put-call parity, so a settlement can be off by 1 to 2 points. The intervals are wide: they rule out a large edge, not a small one. Rerun before quoting these numbers for a different year.

### Scheduled events: FOMC minutes against decision days

Sample: 576 sessions, 2024-09-03 to 2026-12-29, SPY five-minute bars (Unusual Whales), with release dates from the Federal Reserve calendar. Every figure is a median, and moves are absolute, measured from 14:00 ET.

| From 14:00 ET | Minutes released (18 days) | Rate decision (19 days) | All other days (539) |
|---|---|---|---|
| Move after 30 minutes | 0.08% | 0.13% | 0.08% |
| Move to the close | 0.14% | 0.35% | 0.14% |
| High-low range, 14:00–15:00 | 0.29% | 0.88% | 0.24% |
| That range ÷ the 09:30–14:00 range | 0.41× | 1.35× | 0.30× |

- **FOMC minutes are close to a nonevent for the index.** The hour after the release is slightly wider than usual, and the move to the close is the same as on an ordinary day. Do not buy a straddle or a single leg because the minutes are due.
- **A decision day is a different day.** The hour from 14:00 alone usually covers more range than the whole session before it.
- **Limits.** Eighteen releases rule out a large usual effect, not a rare large one. The biggest move on a minutes day (2025-04-09) belonged to the tariff pause, not to the minutes.

---

## 2. Gate before any 0DTE entry

Answer all six in one line each. If the reason (2) or the exit (5) is missing, the verdict is no trade. If the user has not given a risk budget, state the maximum loss per ticket and leave the count open. If only market data is missing, hold the verdict, say which number is needed, and ask once, as Data Access in [`../SKILL.md`](../SKILL.md) sets out.

1. **Calendar.** Scheduled data, Fed speakers, auctions, an early close (all clock times below move with it), and whether the contract is SPXW (settles on the 16:00 close) or the monthly SPX (stops trading the day before and settles on the opening print). **A release on the calendar is not a driver until it is checked.** Before a scheduled event becomes the reason for a trade or a forecast:
   - **History:** compare the move after past releases with the same clock window on ordinary days (§1). Use at least 15 releases, or say how few there are.
   - **Pricing:** compare the implied move for that one day with the days next to it. For a later day, take the ATM straddle to that day's close and to the close before it: one-day move ≈ √(later² − earlier²).
   - If neither stands out, list the event under Calendar only. Tie the triggers to price levels or a close, not to the release.
2. **Reason.** Why this level, by what time. "GEX is large there" is not a reason on its own (§1).
3. **Reach.** Distance from spot to the target against the current ATM straddle. Beyond one straddle, say so and give the odds the chain implies.
4. **Payoff.** Cost, maximum value, both breakevens, and what settlement pays at spot, at the centre, at each wing, and one straddle either side of spot. A 20-wide butterfly bought at 4.00 has breakevens 16 points either side of the centre and is worth at most 5× its cost.
5. **Exit.** The sell levels, the time you are flat, and the price that proves the idea wrong. Write them before entry (§4).
6. **Size.** The whole debit is the stop, because the typical losing trade loses all of it. Set the risk budget and the daily loss limit first, then tickets = budget ÷ debit, rounded down (zero is a valid answer) ([pitfall 30](pitfalls/30-stop-distance-determines-size.md), [pitfall 31](pitfalls/31-daily-loss-limit-drawdown-governor.md)).

---

## 3. Structure by view

| View | Structure | Watch for |
|---|---|---|
| Price reaches a level and stays there | Butterfly centred on the level | It needs level **and** time. It reads low until late, then moves fast |
| Price moves to a level, time unclear | Vertical with the short strike at the level | Close to full value well before 16:00: sell rather than wait for the last few cents |
| A fast move in the next minutes, with a trigger you can name | Single leg | It needs the trigger now. In a tight range with no news, decay wins |
| The range holds from here | Defined-risk condor or iron butterfly, only with a reason beyond "the range is set" | The morning range breaks on about nine days in ten, so a quiet morning alone is not a reason ([ICT framework](ict-framework.md), R5). Never uncovered |

- **A cheap butterfly is not a good butterfly.** The low price is the low probability. Compare cost with the chain's own odds, not with the maximum payoff.
- **Do not fight a quiet tape with a single leg.** A put bought on a small dip inside a range, with no headline behind it, pays only if the range breaks before the premium decays.
- **Set the width from the day.** After a low-gamma close, widen the wings or stand aside: the afternoon range runs about 1.7 times as wide as after a high-gamma close.

---

## 4. Exit clock

| Time (ET) | Decision |
|---|---|
| Entry | Sell levels and flat time are already written. Scaling out in parts is fine: it narrows the outcomes, and does not raise the average |
| 14:30 | Recheck the reason. If price is not near the level and nothing has changed, the ticket is working on hope |
| **15:40** | Decide now: flat, or hold the close on purpose. Say which |
| 15:44 | Default flat time for a butterfly near its centre. What is left is a coin flip with a wide spread of outcomes |
| **15:50** | Closing order imbalances are published. Do not open or panic out of a trade in the minutes before it. Either leave earlier or have the plan for both directions |
| 16:00 | SPXW settles on the close. An open butterfly is worth its wing width minus the distance to the centre (never below zero), not its 15:44 mark |

When a trade is up and the plan says sell, sell the planned part. When it is up and there is no plan, that is the error to record, whatever happens next.

---

## 5. Matching news to the minute

Web articles rarely carry a clock time. Use the user's own time-stamped feed, then test each headline against one-minute bars before calling it a cause. The feed is the `news_source:` line in the user's `CLAUDE.md` or `AGENTS.md` (project, then `~/.claude/` or `~/.codex/`). Without that line, ask which feed they use and offer to save it ([`commands/setup.md`](commands/setup.md) step 7). Do not pick a provider for them, and do not guess a minute from an article.

1. Mark the turning minutes on the index first, before reading any news.
2. Pull the **most exposed names**, not only the index: chips for an AI order, rare-earth stocks for a China trade headline, long bonds for a data print. The minute they jump is when the market knew, and it can come before the feed's own stamp.
3. Grade each headline: **matches** (exposed names move first, then the index), **no reaction**, or **too late** (the move came first).
4. A turn with no matching headline is reported as "no catalyst found". Do not attach the nearest headline to it.

To show the result, draw it: `python3 <skill dir>/scripts/news_tape.py day.json --out day.svg` puts the headlines on the price line, highlights each reaction and shades a move with no headline. The file format is at the top of the script. It works for any ticker with one-minute bars, or with a CSV through `--bars`. Look at the rendered chart before sending it.

---

## 6. Review after the close

Run it in this order. Going from P/L backwards turns luck into a rule.

1. **Rebuild the fills.** If the record shows only a net price for a combination, recover the strikes from the options tape: match time, size and net price, and test verticals **and** 1-2-1 butterflies. The same strikes on the way in and out confirm the match. Label a one-sided match as inferred.
2. **Set the scope.** Only trades closed or expired that day. Hedges and positions held for later are listed apart.
3. **Draw the tape**: turning minutes, range, straddle at each entry.
4. **Match the news** (§5).
5. **Split each trade** into reason, structure, entry, exit, and luck. A headline nobody could have known is luck, in both directions.
6. **Compute the counterfactual** at 15:44 and at settlement for every trade, winners included.
7. **Count before you conclude.** One day is a handful of trades. A lesson becomes a rule only after it holds on the trader's own longer history **and** on a market sample with a control. Otherwise write it down as a hypothesis.

A review meant for sharing shows percentages of premium only: no dollar amounts, contract counts or account figures.

---

## 7. Output

```
Verdict:    trade / no trade / on hold for <number>, and the one fact that would change it
SPX 0DTE — <date, time ET> · spot <x> · ATM straddle <x> (<% of day left>)
Calendar:   <prints / speakers / early close>
Gamma:      prior-day net gamma <low / mid / high third> → expected afternoon range <x>
Reason:     <why this level, by when>          Reach: <distance> = <n>× straddle
Structure:  <legs>  cost <x>  max <x>  breakevens <x / x>
Settles at: spot <x> · centre <x> · wings <x / x> · spot ± 1 straddle <x / x>
Exits:      <sell levels> · flat by <time> · wrong below/above <x>
Size:       budget ÷ debit = <tickets>, full debit at risk, daily limit <x>
```

With no live chain, compute every line that the user's own strikes and cost allow, label them as the user's numbers, and mark the rest missing.

---

## 8. Worked example (hypothetical numbers)

SPX sits near 6000 through a quiet afternoon. A 5980/6000/6020 call butterfly bought at 4.00 is marked at 14.00 at 15:44, with spot at 6001. The position looks finished.

- **Flat at 15:44:** 14.00, or 3.5× the cost.
- **Close at 6001:** settles at 19.00.
- **Close at 6010:** settles at 10.00.
- **Close at 6018:** settles at 2.00, half the cost, after a 17-point move. In the sample, a move that size or larger came in the last 15 minutes about one day in ten.

Over the full sample the hold averaged zero, so holding is not wrong by itself. It is a new bet on the close, and it has to be chosen as one.

---

## Related

- [`gamma-framework.md`](gamma-framework.md): the levels and regime layer. §1 here limits its use on SPX 0DTE to distance.
- [`strategies.md`](strategies.md): structure selection for longer expiries.
- [pitfall 13](pitfalls/13-take-profit-discipline.md) (planned exits), [pitfall 17](pitfalls/17-dealer-flow-not-retail.md) (dealer flow on expiry day; its pin rule is not supported on SPX 0DTE, see §1), [pitfall 33](pitfalls/33-denominator-before-framing.md) (count before framing).
- [`unusual-whales.md`](unusual-whales.md) §6: which SPX root each endpoint wants.
