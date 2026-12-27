---
type: Framework
title: ICT / Smart Money Concepts Framework (liquidity, FVG, order blocks, kill zones)
description: Operational definitions for the ICT (Inner Circle Trader) vocabulary, its translation into orderbook microstructure, an evidence grade per claim from a two-year 5-minute test on QQQ and SPY, fifteen years of daily ETF bars and nine years of daily bars on 113 large-cap stocks, and the rules for using ICT levels with options. ICT supplies location and timing. It does not supply direction.
tags: [ict, smc, liquidity-sweep, fair-value-gap, order-block, kill-zone, market-structure, power-of-three, price-action, evidence-grading]
generated: { by: "project:slash-trade", at: "2026-11-12T17:10:00Z" }
---

# ICT / Smart Money Concepts Framework

ICT (Inner Circle Trader) is a discretionary price-action method. Its community variant is called SMC (Smart Money Concepts). The vocabulary is everywhere in futures and retail trading chats: liquidity sweep (扫流动性 / 扫损), fair value gap (FVG, 公允价值缺口), order block (订单块), kill zone (杀戮区), market structure shift, premium / discount, Power of 3.

This file does three jobs:

1. **Translate.** Every term gets a definition you can check on OHLC bars, and a mapping to the primitives in [`price-action-framework.md`](price-action-framework.md).
2. **Grade.** Each core claim was tested mechanically against a no-memory null (§4).
3. **Constrain.** §5 says what an ICT level may and may not be used for in an options read.

**Critical rule.** ICT supplies **location** (where resting orders sit, where a thesis is invalidated) and **timing** (when the session's range gets set). It does **not** supply direction. In the test in §4, none of its mechanical entry patterns beat a market with no memory. Direction still comes from the five pillars in [`stock-evidence-framework.md`](stock-evidence-framework.md). An ICT pattern is never a row in the evidence table and never adds to the bull-conviction count.

---

## 1. The model, and which half to keep

ICT's own account: price is "delivered" by an interbank algorithm (IPDA) that moves between two jobs. It seeks **liquidity** (clusters of resting stop and breakout orders), and it rebalances **inefficiency** (price ranges that traded one-sidedly).

| Half | Verdict | Why |
|---|---|---|
| Resting orders cluster at visible levels, and reaching them accelerates price | **Keep** | Documented. Executed stop-loss orders cluster at obvious levels, and trends run unusually fast when price reaches them ([Osler, NY Fed Staff Report 150](https://www.newyorkfed.org/research/staff_reports/sr150.html)). A triggered stop is a market order, which is Primitive 1 (flow imbalance) and Primitive 4 (vacuum zones) in the price-action framework. |
| One algorithm, or "smart money", hunts those orders on purpose and then reverses | **Discard** | Intent is not observable, and the story explains every outcome after the fact. The mechanical flows that can actually be measured are dealer hedging ([`gamma-framework.md`](gamma-framework.md), [pitfall 17](pitfalls/17-dealer-flow-not-retail.md)) and worked parent orders ([`parent-order-flow-framework.md`](parent-order-flow-framework.md)). A single print is not smart money ([pitfall 02](pitfalls/02-single-flow-not-smart-money.md)). |

---

## 2. Vocabulary → checkable definition → translation

Fix the timeframe before applying any definition. A pattern on 1-minute bars and the same pattern on daily bars are different objects.

### Liquidity and structure

| Term | Checkable definition | Translation |
|---|---|---|
| **Liquidity pool**: buy-side (BSL) above highs, sell-side (SSL) below lows | A level where stops and breakout orders plausibly rest: prior-day high / low (PDH / PDL), prior-week high / low, a session high / low (Asia, London, premarket), equal highs / lows (two or more swing points within a small tolerance), a round number | Resting stop orders. Above a high sit buy stops (shorts' stops plus breakout buyers). Below a low sit sell stops. |
| **Sweep / raid / stop hunt / liquidity grab / turtle soup** | Price trades through a pool and then **closes back inside** on the chosen timeframe | A failed break: the stops were consumed and no vacuum formed behind them (Primitive 4). The label exists only **after** the reclaim close. Before it, the same bars are a breakout. |
| **Displacement** | One bar, or a short run, with a range of at least ~1.5–2 × ATR that closes near its extreme | One side of the book eaten quickly (Primitive 1) |
| **BOS** (break of structure) | A close beyond the last swing point **in the trend direction** | Trend continuation |
| **MSS** (market structure shift); SMC calls it **CHoCH** | After a sweep, a close beyond the most recent swing point **against** the prior move | The first evidence of reversal. It is the trigger in most ICT entry models. |
| **CISD** (change in state of delivery) | A close through the open of the candle run that made the sweep | An earlier and noisier version of MSS |
| **SMT divergence** | Two correlated instruments (ES and NQ): one takes a pool, the other does not | Relative strength. The same read as the three-complex divergence in [`overnight-futures-framework.md`](overnight-futures-framework.md). |

### Zones ("PD arrays")

| Term | Checkable definition | Translation |
|---|---|---|
| **Fair value gap (FVG)**; bullish = BISI, bearish = SIBI | Three bars. Bullish: `low[3] > high[1]`, and the zone is `high[1]…low[3]`. Bearish is the mirror. The midpoint is called consequent encroachment (CE). | A three-bar vacuum zone (Primitive 4): the middle bar ran through prices where the other side never traded back |
| **Inversion FVG** | An FVG that price later **closed** through. It is then read with the opposite role. | Old support as resistance, restated |
| **Order block (OB)** | The last opposite-coloured candle before a displacement that broke structure. The zone is that candle's range. | Where the order that started the move is assumed to have been worked. OHLC cannot show this. Flow can, through the parent-order framework. |
| **Breaker** | An order block that price closed through. Its role flips. | A failed level |
| **Dealing range, premium / discount, equilibrium** | The range between the governing swing high and low. Above 50% is premium (look to sell), below is discount (look to buy). | Location inside a range. It means something only in a ranging regime (Primitive 7). |
| **OTE** (optimal trade entry) | A 62–79% retracement of the displacement leg | A deep-pullback entry |
| **Draw on liquidity (DOL)** | The pool price is expected to reach next | A **target level with no clock** (see rule R6) |

### Time

| Term | Definition (New York time) | Translation |
|---|---|---|
| **Kill zones** | Asia 20:00–00:00, London 02:00–05:00, NY AM 07:00–10:00 (some sources run it to 11:00), London close 10:00–12:00, NY PM 13:30–16:00. Sources disagree on the edges. | The intraday volatility clock: opens, session overlaps, and the 08:30 data block |
| **Silver Bullet** | An FVG entry taken only inside 03:00–04:00, 10:00–11:00 or 14:00–15:00 | A time filter on the FVG entry |
| **Macros** | Short windows of about 20 minutes (for example 09:50–10:10). The lists are not standardized across sources. | Unverifiable as taught |
| **Power of 3 / AMD** | Accumulation (a range), manipulation (a false move against the day's eventual direction, the "Judas swing"), distribution (the real move) | Range, then failed break, then trend day. It is a hindsight label unless the day's direction was written down first. |
| **NWOG / NDOG** | New-week / new-day opening gap: Friday close to Sunday open, or the 17:00 close to the 18:00 open, in futures | An opening gap used as a reference level |
| **IPDA lookbacks** | The 20 / 40 / 60-day highs and lows | Donchian-style range extremes |

---

## 3. The entry models, reduced to four fields

Every ICT setup is a location, a trigger, an invalidation and a target. Write all four **before** the trigger fires.

| Model | Location | Trigger | Invalidation | Target |
|---|---|---|---|---|
| **2022 model** (the base pattern) | A pool on the higher timeframe | Sweep of the pool, then displacement the other way that closes through a swing (MSS) and leaves an FVG. Enter on the return into that FVG. | Beyond the sweep extreme | The opposite pool |
| **Silver Bullet** | Any intraday pool | An FVG formed by displacement inside 10:00–11:00 (or 03:00–04:00, 14:00–15:00) | Far side of the FVG | The next pool, with a fixed minimum distance |
| **Unicorn** | A breaker that overlaps an FVG | The return into the overlap | Beyond the breaker | The opposite pool |
| **Turtle soup** | A prior high or low | The sweep and reclaim itself, with no wait for MSS | Beyond the sweep extreme | The middle of the range, or the opposite side |
| **Power of 3 day** | The session open, or the midnight open in futures | A false move against the higher-timeframe bias during a kill zone | Beyond the false-move extreme | The pool on the bias side |

Each model fades a level. The opposite trade (a held break, traded with the break) uses the same bars up to the trigger. A plan that does not say which of the two it is, and at what price it becomes the other, is not a plan. This is the consistency check in the system-review row of [`commands/analysis.md`](commands/analysis.md).

---

## 4. Evidence grades

**The test.** Five-minute bars for QQQ (506 full regular sessions, 2024-10-29 → 2026-11-11) and SPY (515, 2024-10-16 → 2026-11-11), plus daily bars for ten index and sector ETFs (SPY, QQQ, IWM, DIA, XLF, XLE, XLV, XLI, XLP, XLU; 2011-11 → 2026-11). Every pattern was defined mechanically as in §2. FVGs had to be at least 0.25 × ATR(14). A sweep was a raid of the level followed by a 5-minute close back through it within 30 minutes. Entries were at the bar close or at a limit on the near edge of the zone, and exits were at the session close or at a fixed barrier. No costs were charged.

A second test covers the daily-chart form of the sweep on single stocks, the failed breakdown: daily bars for 113 liquid US large caps, 2017-04 → 2026-11, 238,830 stock-days. A breakdown day closes below the lowest low of the prior 20 sessions, in the bottom 35% of a bar at least 1 × ATR(14) tall. The entry is a close back above that day's open within two sessions, and the stop is the lowest low in between.

**The nulls.** A hit rate means nothing without a baseline, so each result is set against:

- a **sign-flip null**: every 5-minute return keeps its size and its place in the day, and its direction is randomized. The volatility clock is preserved and all directional structure is removed;
- a **reflection null**: every bar is mirrored with probability ½, range intact. FVGs still appear in it, by chance;
- an **adjacent-zone placebo**: the same-size zone immediately beyond the real FVG, where no imbalance printed;
- for the stock test, **random days in the same stocks** with the same stop distance, and breakdowns that were **not** reclaimed. That universe is today's large caps, so survivorship flatters every long result in it. Read its rows against each other, not against zero.

| Claim | Result | Grade |
|---|---|---|
| "The NY morning sets the high or low of the day" | At least one extreme of the regular session formed in 09:30–11:00 on **88% (QQQ) / 83% (SPY)** of days. On the close-to-close path the figures were 87% / 83%, against a sign-flip null of **85% / 80%**. | **Descriptive.** True, and almost entirely the volatility clock. An extreme forming early says nothing about which one it is. |
| "Once the morning range is in, it holds" | **Both** extremes fell inside 09:30–11:00 on only **10% / 7%** of days. With the 11:00 price in the outer third of the morning range, the opposite morning extreme survived to the close 78% / 71% of the time, against a null of 74% / 69%. | **Weak.** Three to four points over the null, between one and two standard errors per ticker. The morning range itself breaks on nine days in ten. |
| "A raid of the prior day's high or low is a stop hunt, so fade it" | Raids that closed back inside the level by the close: PDH **34% / 44%**, PDL 47% / 55%, premarket high 47% / 45%, premarket low 52% / 51%. | **Unsupported.** A raid of the prior-day high held more often than it failed (the sample is a bull market). |
| "Sweep, then reclaim, is the entry" | 71–84% of raids printed a 5-minute close back through the level within 30 minutes, so the sweep picture is the usual case. Fading at that reclaim close and holding to the session close had a **negative mean in all 8 level × ticker cells** (−2 to −15 bps). Three filtered versions were also run: raids inside 09:30–11:00 only, with-trend only (fade a low raid only above the 20-day average, a high raid only below it), and both. Of the 32 cells in total, 30 were negative, and the largest t-statistics, around −2, were on the wrong side. | **Unsupported**, including with the usual ICT filters |
| "A failed breakdown in a strong stock is the buy" (the daily sweep: range, fake-out, reversal) | 1,494 entries. A 20-session trade with the stop made **+0.23 R ± 0.15**; random days in the same stocks with the same stop distance made **+0.23 R ± 0.05**. Twenty-session return minus QQQ: +0.76% ± 0.44 for the rule, **+0.91% ± 0.28 for breakdowns that were not reclaimed**, +0.70% ± 0.22 for a 20-day breakout. Being above the 200-day average, a gap-up reclaim and the index trend did not separate the results. The rule lost in 2020 (−0.47 R, 81% stopped) and was flat in 2022. | **Unsupported.** It earns what a random entry earns. The reclaim buys a sturdier stop (58% stopped against 75%) for an entry about 5% higher. It does not buy return. |
| "Fair value gaps get filled" | Same-session retest of a 5-minute FVG: **84–86%**. Reflection null: **84–85%**. | **Descriptive.** Chance gaps in a memoryless series fill at the same rate. |
| "An FVG is support / resistance on the retest" | Limit entry at the near edge, stop at the far edge, target 1× or 2× the gap height. Mean outcome at 1× was −0.16 to −0.22 R, against a reflection null of −0.17 R and an adjacent placebo of −0.15 to −0.18 R. (The negative level is bar-resolution bias shared by all three. Only the differences matter.) | **Unsupported.** No difference from the null or from the placebo. |
| "Daily FVGs are institutional support" | 4,584 bullish and 3,149 bearish daily gaps, 20-session horizon. Bullish 1×: −0.13 R (null −0.23, adjacent placebo −0.16). Bearish 1×: −0.26 R (null −0.23, placebo −0.26). | **Unsupported.** Longs beat the driftless null and shorts trail it by about the same amount. That is the upward drift of the sample. The gap adds roughly 0.03 R over the adjacent zone, inside one standard error. |
| "The opening move is manipulation; the real move is the other way" (Judas swing, AMD) | The 10:00 → 16:00 return opposed the 09:30 → 10:00 move on **48% / 47%** of days. Fading the first 30 minutes returned −4 bps. | **Unsupported.** A mild lean toward continuation, not significant. |
| "Smart money engineers these moves" | No operational definition | **Untestable** |

**Limits of these tests.** The intraday test covers two index ETFs in a rising two-year window, regular hours only, with entries on 5-minute closes. The single-stock test is daily only and its universe is survivors. Neither test covers index futures or the Asia and London sessions (the stack serves only about 18 sessions of 5-minute futures bars, too few for a test), 1-minute entry models, or the discretionary parts of the method: the higher-timeframe bias and the choice of which pool is the draw. Those parts have no checkable definition. Any edge a practitioner has lives there, and it cannot be told apart from ordinary discretionary skill.

**What would change a grade.** A pattern defined before the data is examined, tested on the instrument and session it will be traded on, that beats the same-volatility null by more than its costs, out of sample.

---

## 5. Rules for using ICT in this skill

**R1. Answer in the user's terms and decide with the pillars.** When a question arrives in ICT language, map the levels (§6) so the answer is legible. Take direction from the evidence table, and never write "the sweep is bullish".

**R2. The label comes after the close.** Until a bar closes back inside the level, a move through a pool is a break. State the pool, the reclaim condition and the invalidation price before the fact. "It is just a liquidity grab" said during the break is the hold-through-invalidation error in [pitfall 04](pitfalls/04-flip-on-invalidation.md). The base rate is against it: a raid of the prior-day low closed below that low on about half of the days, and buying the reclaim lost money on average.

**R3. Use pools to place levels.** This is the part worth keeping.

- Do not set a stop, an alert or a short strike **at or just beyond** an obvious pool (equal lows, PDL, the prior-week low). That is where stops cluster and where price accelerates when they trigger.
- Judge invalidation on a **close**, not a touch. This is [pitfall 27](pitfalls/27-retest-entry-confirmation.md): buy the confirmed hold.
- A defined-risk options structure survives a wick that would take out a tight stock or futures stop. That is a real advantage of expressing an ICT-located idea in options, and it is paid for in theta and vega, so the vega check in [pitfall 19](pitfalls/19-direction-vega-independent-axes.md) still applies.

**R4. Size from the stop, in ATR units.** ICT stops ("behind the FVG", "behind the order block") are often a fraction of an ATR. Convert the stop distance to ATR on the holding timeframe and reject anything under 0.2 ATR, per [pitfall 30](pitfalls/30-stop-distance-determines-size.md). A 5-minute FVG of 0.25 ATR(5m) is noise against a multi-day option position.

**R5. Use the session clock as a clock.** By 11:00 ET one extreme of the day is usually in, and the morning range still breaks on about nine days in ten. Two consequences: do not open intraday short-gamma (a 0DTE condor, a tight strangle) on the argument that the range is set, and do not read a pre-11:00 high or low as the day's extreme. The window says when volatility arrives. It does not say which way.

**R6. A draw on liquidity is a level without a time.** An options trade needs both. Before turning "the target is the prior-week high" into a structure, add an arrival window and check it against the implied move for that expiry. Then run the normal structure selection in [`strategies.md`](strategies.md).

**R7. Match the timeframe to the holding period.** ICT entry models live on 1- to 15-minute bars. A position held for days or weeks can use only daily and weekly levels, and on daily bars a bullish FVG behaved like any other pullback level in an uptrend (§4).

**R8. Where gamma is measurable, cite gamma.** On index products and heavy 0DTE names, dealer hedging is the resting flow that can be measured. When an ICT level and a GEX level coincide, the mechanism is the gamma level ([`gamma-framework.md`](gamma-framework.md)). When they disagree, say so and weight the measurable one.

**R9. Single stocks: a gap is not an imbalance to be repaired.** A regular-hours chart turns every overnight gap into an "FVG". An earnings gap is a repricing (Primitive 7). Whether it retraces is a question for [pitfall 20](pitfalls/20-post-earnings-momentum-vs-fade.md), with flow data, and not a fill to be expected. The same holds for a failed breakdown on the daily chart: it names an invalidation level, the breakdown low, and it is not a reason to buy (§4).

---

## 6. Output: the ICT map

When the user asks in ICT terms, or asks where the stops are, add this block to the read. It is a map of levels. The source line says which bars it was built from.

```
ICT map — <TICKER>, <timeframe>, bars through <date / session>
Pools above (BSL):   <level> (<why it is a pool: PDH / equal highs / prior-week high>), …
Pools below (SSL):   <level> (<why>), …
Open FVGs:           <low–high> (<bull / bear>, <date formed>, <untested / partly filled>), …
Dealing range:       <swing low> – <swing high>; spot at <x>% (premium / discount)
Session clock:       <where in the day>; AM range <low–high>, <broken / intact>
Pending:             pool <level> — sweep needs a <timeframe> close back <above / below> it; a close beyond it is a break
Evidence grade:      location and timing only (ict-framework §4). Direction: see evidence table.
```

**Data.** For futures, run the [`levels`](commands/levels.md) command: a bundled script computes this map for ES, NQ, GC and CL (or any CME root) from Unusual Whales futures candles and draws it as a chart page and a TradingView Pine script. For a stock or ETF, build the map from the OHLC endpoint (the OHLC row and the daily-candle trap in [`unusual-whales.md`](unusual-whales.md)), or from the TradingView tiers without it. Compute the levels from bars and do not read them off a chart image.

---

## When it helps

- Reading a chat, a KOL post or a plan written in ICT vocabulary
- Placing stops, alerts and short strikes away from obvious stop clusters
- Naming the invalidation level of a trade before entering it
- Timing: when the session's volatility arrives, and when a range claim is premature

## When it fails or does not apply

- **As a direction signal.** Every mechanical version tested had no edge (§4).
- **As an explanation after the fact.** The vocabulary fits any chart once the outcome is known: a failed break is a sweep, a held break is a BOS, a failed FVG is an inversion.
- **Thin names.** One print makes or takes any level ([pitfall 12](pitfalls/12-manipulator-tape.md)).
- **Event days.** An earnings gap, CPI or FOMC reprices the whole tape, and the pre-event levels belong to the old consensus (Primitive 6).
- **Charts with many zones.** With several timeframes and five zone types, some zone sits near every price. Proximity to "a level" is then not information ([pitfall 33](pitfalls/33-denominator-before-framing.md): count the denominator).

---

## Cross-References

- [`price-action-framework.md`](price-action-framework.md) — the primitives this vocabulary maps onto (P1 imbalance, P4 vacuum zones, P6 high-volume break, P7 repricing)
- [`gamma-framework.md`](gamma-framework.md) — the measurable level framework for index and 0DTE-heavy names
- [`parent-order-flow-framework.md`](parent-order-flow-framework.md) — what the order-block idea points at, read from flow and not from candles
- [`commands/levels.md`](commands/levels.md) — the command that computes and draws this map for futures
- [`overnight-futures-framework.md`](overnight-futures-framework.md) — the Globex session clock (Asia / London / 08:30) that the kill zones sit on
- [`stock-evidence-framework.md`](stock-evidence-framework.md) — where direction comes from
- **Pitfall 02** — a single print is not smart money
- **Pitfall 04** — flip on invalidation: a break is a break until the reclaim close
- **Pitfall 17** — dealer flow, not a hidden hand
- **Pitfall 27** — buy the confirmed hold, not the touch
- **Pitfall 30** — stop distance sets size; reject sub-0.2-ATR stops
- **Pitfall 31** — the day stop that intraday ICT plans usually lack
- **Pitfall 33** — denominator before framing: count the zones before crediting one
