---
type: Framework
title: Options Strategy Selection Framework
description: Match options structures to IV regime, direction, and asymmetry; covers bull-conviction count, LEAPS replacement, VIX hedges, position management.
tags: [strategy-selection, iv-regime, vega, asymmetry, vix-hedge, leaps]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

# Options Strategy Selection Framework

Decision framework for matching options structures to market state.

---

## Three Axes Must Match: Direction, Vega, AND Asymmetry

> Direction and vega are independent axes (**pitfall 19**), and **asymmetry / upside profile** is the third (**pitfall 24**): a structure that matches direction + vega can still be catastrophically wrong if it caps upside in the very scenario you predicted. Jade Lizard, Iron Condor, Calendar, and Diagonal all cap upside — they are neutral or pin structures. When the bull-conviction count is ≥ 4 (see below), they are forbidden regardless of vega-axis fit.

### Bull-Conviction Count (mandatory pre-structure check)

Tally before picking structure. Each = 1 point. **First write the graded-metric line** ([pitfall 38](pitfalls/38-graded-metric-follows-the-regime.md)): *what is the tape grading this week, and what was the recent drawdown made of?* If the live fear is a metric the print feeds (financing, free cash flow, a key customer's credit), the "de-risked" and "new information / guide raise" items score 0 until that fear resolves.

- [ ] 3+ independent channel checks aligned bullish
- [ ] Sector / thematic narrative actively re-rating
- [ ] Stock down >20% from recent high (de-risked setup)
- [ ] Past 4 quarters: ≥3 positive earnings reactions
- [ ] NEW information likely to be disclosed (new customer tier, new product class, guide raise, M&A)
- [ ] Net options flow back-month bullish (call premium dominance, 5-day rolling)
- [ ] Short interest >10% (squeeze potential)
- [ ] Implied move materially below recent realized average

**Score ≥ 4 → high-conviction bull → asymmetry rule activates → banned structures take effect.**

Score each item from the five-pillar evidence table in [`stock-evidence-framework.md`](stock-evidence-framework.md) §3, not from options flow alone. An item whose pillar was not pulled scores 0, and the reply says so.

For a high-conviction bear, tally the inverse of each factor. At ≥ 4 the banned list is the bear row of the Banned-Structure Quick Reference below, and the P/L matrix columns become spot, −10%, −20%, −35% and −50%. A bear put debit spread is allowed.

---

## Structure-to-Regime Matching

**Pick the row by IV regime first, then check direction**, not the other way around. The IV regime picks the side, not the edge: before using any credit row, run the "About to SELL premium" gate in [`commands/analysis.md`](commands/analysis.md).

| Regime | Best Structure | Vega sign | Caps upside? | Why |
|--------|---------------|---|---|-----|
| **High IV (IV Rank >70) + mildly bullish** (conviction <4) | Bull put spread (credit) | **short** | At credit | Collect IV crush + directional alignment, modest upside acceptable |
| **High IV + HIGH-conviction bull (≥4)** | **Bull put spread, OR long call (accept vega tax), OR bull put spread + long call. With no dated event before expiry, also a cash-secured short put far OTM or a risk reversal** | short / mixed / long | varies — must be uncapped OR small credit accepted | **Asymmetry rule** — banned: Jade Lizard, IC, calendars, covered calls |
| **High IV + bearish** | Bear call spread (credit) | **short** | At credit | Same — sell IV, right direction |
| **High IV + neutral/range-bound** (NO directional conviction) | Iron condor | **short** | Both sides | Double-sided premium harvest — ONLY when truly no directional edge |
| **High IV + manipulator-tape (APP/MSTR/COIN/PLTR), no dated event before expiry** | Jade Lizard + leveraged-proxy scalp | short | At credit | Manipulator tapes whip both directions — Jade Lizard fits because you genuinely have no directional edge. **NOT a substitute for "high IV + bullish".** |
| **Low IV (IVR <30) + directional, with a reason for IV to rise** | **Outright long call / put**, usually 2–3 expiries out; a calendar if the directional view is weak and conviction <4 | **long** | Outright: no. Calendar: yes, at the strike | The only rows here that actually earn from IV rising. See "How Much Vega" below |
| **Low IV (IVR <30) + directional, no IV view** | Bull call / bear put **debit spread**, or an outright if the target is past the short strike | **≈ 0** (spread) / long (outright) | Spread: at the short strike | Low IVR points to the long-premium side; a credit here needs a measured positive VRP ([pitfall 36](pitfalls/36-ivr-ranks-vol-vrp-prices-it.md)) and smaller size. It does not make a vertical a vega trade |
| **Mid IV (IVR 30–70) + directional** | Debit vertical, or an outright if IV should rise into a catalyst; credit vertical if IV should decay through a quiet window and pitfall 36 supports the sale | ≈ 0 / long / short | At the short strike, except the outright | IVR does not pick a side here; the IV view and the target do |
| **IV at its 1-year floor (percentile ≤10) + scheduled event 30–60 days out** | **Ramp trade**: long call 2–3 expiries out (long delta + long vega) converted to a spread at T−1; or, at conviction <4 only, a no-event/event calendar (positive carry); event-month naked buys only from ~T−15 | **long** | Uncapped until the T−1 conversion | The pre-event IV ramp is the base rate and the pre-event forward VRP flips negative — but event-month theta beats an average ramp at T−40. Pitfall 37 |
| **High IV term skew (front >> back)** | Calendar / diagonal | mixed | At short strike (PIN) | Sell expensive front, own cheap back — ONLY if implied move < strike distance × 0.75 AND directional conviction <4 |
| **Uncertain direction, want to bet on move** | Long straddle — ONLY if IV <50% | long | Uncapped | Otherwise IV crush kills you |

**Sanity-check sequence before submitting any directional trade**:

1. **Vega sign and size**: Long vega at IVR <30 ✓, short vega at IVR >70 ✓, either side at 30–70 with the IV view stated. Quote the net vega as a number; a debit vertical is close to zero and does not count as long vega. And at a 1-year floor with a scheduled event 30–60 days out, long vega is the *default*, expressed per pitfall 37 (carrier, clock, T−1 conversion), not as a naked event-month buy
2. **Direction**: Net delta sign matches directional thesis
3. **Asymmetry** (the often-missed step): Compute max P/L if your **high-conviction scenario** prints — bull case +20%, +35%, +50% for bull trades; bear case symmetric. If the bull-conviction count is ≥ 4, apply the reject test in Hard Rule 3.

Defaulting to the wrong vega side is the most common framework-violation failure mode. Defaulting to a **capped-upside structure when bull conviction is high** is the *second* most common — and is more expensive because the move usually prints precisely when conviction is high.

### How Much Vega: Outright, Calendar or Vertical

Do not default to a debit spread. "Debit" says cash went out, not that the position is long vega. In a vertical the short leg cancels most of the long leg's vega, and the net sign flips from long to short as spot moves from the long strike past the middle of the strikes toward the short strike. Decide first whether IV is part of the trade, then choose:

| What you expect | Structure | What it costs you |
|---|---|---|
| Direction only; no reason for IV to rise, or IV likely to fall while you hold (through a print, post-event) | **Debit vertical** | Upside stops at the short strike; almost no gain if IV rises |
| Direction **and** higher IV, or a target well past any sensible short strike | **Outright call / put**, 2–3 expiries out for vega | Full theta and full IV downside; larger debit. Delta usually still drives daily P/L |
| Higher back-month IV, spot staying near a level, conviction <4 | **Calendar** (sell a front expiry with no event in it, buy the back) | Loses on a large move either way. Its vega figure assumes both expiries move together; front IV often moves more, so the real gain can be smaller or negative |
| Higher IV and a large move, direction unknown | **Longer-dated straddle / strangle** | Double theta; needs IV or realized vol to deliver |
| Direction plus an IV ramp into a dated event | **Outright now, sell the upper strike at T−1** ([pitfall 37](pitfalls/37-iv-floor-with-catalyst-is-a-ramp-trade.md)) | Theta until the ramp starts, so check the clock |

**A reason for IV to rise** is something specific: the name's own pre-event ramp history with the clock near its start, a dated unknown not yet in the term structure, or implied running below subsequent realized ([pitfall 36](pitfalls/36-ivr-ranks-vol-vrp-prices-it.md)). Low IVR alone is weak evidence: one spike in the past year drags it down, so check the IV *percentile* too.

**Show these numbers** for the vertical and at least one outright or calendar whenever IVR <30 or the user wants vega:

1. Net vega per vol point, in dollars and as % of the debit
2. Net theta per day
3. The IV rise needed to break even at flat spot by the planned exit date
4. Delta × one ATR against vega × the expected IV move, which shows whether the trade is really direction or vol

Example (a $13.38 stock, IV30 ~61%, IVR 25, 2026-12), per share at mid:

| Structure | Debit | Vega / pt | % of debit | Theta / day | IV rise to break even after 30 days, flat spot |
|---|---|---|---|---|---|
| 58-day 13/16 call spread | 0.97 | 0.0017 | 0.2% | −0.0008 | ~23.5 pts |
| 58-day 14 call | 1.19 | 0.0213 | 1.8% | −0.0129 | ~31 pts |
| 176-day 15 call | 2.09 | 0.0370 | 1.8% | −0.0079 | ~7.5 pts |
| 58/176-day 15 call calendar | 1.20 | 0.0164 | 1.4% | +0.0047 | ~0 pts |

The short-dated outright has vega but theta eats it; the longer outright and the calendar are the vega trades. The spread is a direction trade with a small theta bill.

**When the user says they want vega (吃 vega / 做多波动率)**, start from the outright and calendar rows. Say plainly if the IV evidence is poor or the clock is early, but do not answer with a vertical described as long vega. An outright is still defined risk: the maximum loss is the debit, so size on the full premium unless a stop is set.

### Banned-Structure Quick Reference

| Conviction state | Banned structures |
|---|---|
| High-conviction bull (count ≥ 4) | Jade Lizard, Iron Condor, Calendar, Diagonal, Covered Call, Bear-Call-Spread-component combos |
| High-conviction bear (mirror) | Reverse Jade Lizard, Iron Condor, calendars below current price, cash-secured-put-as-income on falling-knife |
| Neutral (no directional edge) | Naked directional structures (risk reversal, synthetic long/short, single-side debit spreads) |

---

## Counterfactual P/L Matrix (Mandatory for ≥4-conviction Setups)

Before submitting any structure when bull-conviction count ≥ 4, fill out:

| Structure | P/L @ spot | P/L @ +10% | P/L @ +20% | P/L @ +35% | P/L @ +50% |
|---|---|---|---|---|---|
| Candidate A | | | | | |
| Candidate B | | | | | |
| Candidate C | | | | | |

Pick the structure with the **best P/L in your highest-conviction scenario column**. If two structures tie on bull-case, prefer the one with lower max loss in the bear column. A capped credit spread may be chosen over a higher-paying uncapped structure only with a stated reason (vega tax, debit size).

Reference case: SNOW 2026-05 — at the +35% outcome the Jade Lizard models at about −$50/contract and a long $185C at about +$4,500/contract. The matrix makes this visible before entry.

---

## LEAPS Stock Replacement (Cash + LEAPS vs 100 Shares)

Replacing 100 shares with deep ITM LEAPS + cash. **Capital efficiency play, not an alpha generator.**

### Conditions for Validity (ALL must hold)

1. **Delta ≥ 0.85** (extrinsic value < 10% of total premium)
2. **IV Rank < 70** — not at vol peak; otherwise paying peak vega
3. **Holding window ≥ 6 months**
4. **Stock has no/negligible dividend** (dividend forfeited otherwise)

### Mechanics

| | 100 shares ($100) | Deep ITM LEAPS + cash |
|---|---|---|
| Capital tied up | $10,000 | ~$2,500–3,000 |
| Delta exposure | 100 | ~85 |
| Cash carry on idle | $0 | ~$280/yr @ 4% on $7k |
| Max loss | $10,000 | ~$3,000 |
| Dividend | Yes | No |
| Bid-ask drag | Low | Medium |
| Roll/exit friction | None | 5–10% on LEAPS bid-ask |

**The actual edge**: 2–3% annualized cash carry advantage on equivalent delta exposure, with capped downside. NOT vol mispricing capture (see pitfall 16).

### Failure Modes

- **High IVR entry** → vega tax. IV crush from 100 → 50 = ~50% premium loss on entry-IV component alone.
- **OTM LEAPS** (delta <0.7) is leveraged speculation, not stock replacement. Don't conflate.
- **High-dividend stocks** → forgone dividend > cash carry advantage.
- **Bid-ask drag** on roll/exit can exceed cash carry over short holding periods.

### When NOT to Use

- Single-quarter directional bet (use a vertical, or a shorter outright if IV is part of the view)
- Earnings event hedging (use credit structures)
- High IVR period (you're paying peak vega)
- Stock with rich dividend yield (e.g., banks, REITs)

### Cross-References

- Pitfall 11 — LEAPS through earnings = vega tax
- Pitfall 16 — drift vs vol confusion (the wrong reason to like LEAPS)
- Pitfall 18 — roll frequency vs IV thesis (don't over-roll the replacement position)

---

## VIX / Volatility-Hedge Structure Selection

For "short the market" or portfolio-hedge expressions via VIX. **Read [`pitfalls/25-vix-options-futures-mechanics.md`](pitfalls/25-vix-options-futures-mechanics.md) first** — VIX options settle against the VIX *future* of their expiry, not spot VIX. Case study: [`ticker/vix-2026-06.md`](ticker/vix-2026-06.md).

### First decide the job — these are NOT interchangeable

| Goal | Right vehicle | Why |
|---|---|---|
| **Pure directional short** (expect SPX to grind −5/−10%) | **SPY / SPX put debit spread** | Linear, transparent, **no contango, no futures-beta drag** |
| **Convex crash / tail hedge** (want a position that *multiplies* in a vol explosion) | **VIX call debit spread** (or outright VIX call for uncapped) | Convexity in the left tail; cheap absolute premium at low VIX |
| **No directional edge, harvest range** | (not a short) iron condor / put credit spread on SPX | — |

### VIX call-spread mechanics (the four traps)

1. **Anchor strikes to the future, not spot.** Steep contango → a "20 call" is ~ATM when the 2-month future is ~18. Pull VIX9D/VIX/VIX3M/VIX6M for the curve.
2. **Contango bleed** — calls decay as the future converges to spot in calm tapes. Use spreads, shorter-dated, small size; never naked-hold indefinitely.
3. **Futures beta < 1, falling further out** — a spot-VIX spike moves the future a *fraction* (≈0.5–0.65 for 1–3M; less beyond). Nearer-dated has higher beta to a spike. **Build every P/L table off the future, never "VIX +40% → position +40%."**
4. **Debit-spread skew bite** — on a spike, far-OTM call IV explodes most; your short upper leg gains and eats the spread's widening. Wider short strike = cheaper carry but bigger first-day skew bite.

### Selection rules

- **DTE 45–75 days**: enough time to catch a move, carry not yet brutal.
- **Size as insurance**: ~0.5–2% of book; expect to lose premium in calm tapes.
- **Set full size at a calm entry — don't chase the spike** (adding into a ripping VIX pays escalating vol-of-vol on the later lots).
- **The crash column holds the multiples**: a −2/−3% day should be only mildly green even at VIX +40% — that's correct, not failure.
- **Take profit fast**: in backwardation book 60–70% of max value; VIX mean-reverts in days. Don't wait for the cap (pitfall 13 / 23).
- **Roll sparingly** (pitfall 18) — each roll re-pays carry.

### Structure spectrum (carry vs convexity) — match the ratio to conviction

| Structure | Upside | Carry / calm-tape bleed | Right-tail IV | When |
|---|---|---|---|---|
| **1:1 debit spread** (buy 1 / sell 1) | **capped** at short strike | cheapest | net-short the ballooning leg (**skew bite**) | just hedging a tail you don't expect |
| **2:1 long ratio** (buy 2 / sell 1) = spread + 1 extra long call | **uncapped** above short strike | ~2–2.5× the 1:1 | **net-long** the right tail | you have a real crash view and want convexity at moderate carry |
| **Outright calls / wide ladder** | uncapped, steepest | highest | most net-long | strong crash conviction; willing to pay full carry |

- **2:1 = buy LOW / sell HIGH** (e.g. buy 2× 20C, sell 1× 32C): profitable across the whole spike range and uncapped in the deep tail. This is the *opposite* of a textbook call backspread (sell low / buy high), which loses money in the most-likely mid-spike (VIX 25–40) zone — don't build that for a VIX hedge.
- **⚠️ Never invert the ratio**: sell-2 / buy-1 (front-ratio) is **naked-short vol** and lethal in a crash — the exact opposite of what you want here.
- Rule of thumb: **stronger crash conviction → sell fewer / none**; pure tail insurance → stay at 1:1.

---

## Trade Setup Checklist (Before Entering)

1. **Tape check**: What have the last 3 daily closes done? Volume profile? Where's support/resistance?
2. **IV check**: IV Rank 1Y, term structure (weekly vs monthly), direction of IV change
3. **Catalyst inventory**: What's still unpriced? What was just absorbed?
4. **Max-loss check**: Is the worst case acceptable even if everything goes wrong?
5. **Thesis precondition**: What specific fact must hold for this to work? Write it down.
6. **Exit plan**: Under what condition do I close early? Don't improvise at 3 PM Friday.

---

## Position Management Rules

### Close at scratch > hold with negative EV
If you can exit at breakeven while remaining expected value is negative, **exit**. That's a free option on reloading with a better setup.

### Flip > hold on thesis invalidation
If the reason you're in the trade is no longer true, **reverse**. Don't pay for a dead thesis.

### Size inversely to conviction + event risk
Binary-event trades should be **smaller** than trend trades. Edge is lower, variance is higher.

### Reload after IV crush
Post-earnings Friday/Monday often offer 2× cheaper entries for the same thesis. **Wait if uncertain.**

---

## Recurring Setups for Mega-Cap High-Momentum Earnings Plays

### Pre-earnings (T-2 to T-0)
- IV peaks — expensive to buy options
- Prefer credit spreads or stand aside
- **Don't add exposure after 2:30 PM on earnings day** — IV already peaked, flow dries up

### Earnings day (T-0)
- Either already positioned or stand aside
- Initial AH reaction (first 30 min) is noise; liquidity poor

### T+1 (day after earnings)
- IV has crushed — options typically half price
- If thesis continues, reload at the cheaper entry
- Often the best R/R entry point

### T+1 to T+5
- Post-earnings drift — usually continues in direction of initial reaction for 3-5 days
- Don't fight the drift

---

## Key Greeks Reminders

| Greek | Affects | Rule of thumb |
|-------|---------|---------------|
| **Delta** | Direction | ATM ≈ 0.50, OTM declines, ITM rises to 1.0 |
| **Gamma** | Delta change rate | Highest ATM, especially near expiry |
| **Theta** | Time decay | Accelerates in last 30 days, paid by long options |
| **Vega** | IV sensitivity | Highest on long-dated ATM options |
| **Rho** | Interest rate | Usually negligible for <60-day options |

### IV-aware structuring

- **Short premium** (sell options): positive theta, negative vega, profit from time + IV drop
- **Long premium** (buy options): negative theta, positive vega, profit from movement + IV rise
- **Vertical spreads**: minimize vega exposure, isolate direction
- **Calendars / diagonals**: isolate term structure (vega long back / short front)

---

## Meta-Rules for Options Trading

1. **Thesis is editable; position is replaceable**. Never be a prisoner of your prior recommendation.
2. **Tape > opinion**. The chart is always one step ahead of your analysis.
3. **IV structure is a separate dimension from direction**. Both need to be right.
4. **Defined risk > naked risk**. Always know your max loss in dollars before entering.
5. **Exit discipline > entry brilliance**. Most edge is lost in poor exits, not poor entries.
