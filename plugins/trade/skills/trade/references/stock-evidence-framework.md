---
type: Framework
title: Five-Pillar Single-Stock Read
description: Every single-stock analysis weighs five evidence pillars (tape and options, news and catalysts, fundamentals, retail sentiment, macro) before a direction or structure call. Covers sources, freshness rules and traps for each pillar, and how to combine them.
tags: [framework, single-stock, news, fundamentals, retail-sentiment, macro, options-flow, synthesis]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

# Five-Pillar Single-Stock Read

Options flow is one pillar of a stock read. It shows how positions are placed and what the market is paying for volatility. It cannot say why the stock moved, what the next print will be judged on, how crowded the retail side is, or whether the market will carry the name or drag it. A read that stops at the chain often reaches the right structure for the wrong reason, and it cannot say what would prove it wrong.

So every single-stock analysis covers the five pillars below **before** it calls a direction or picks a structure. Each pillar ends in one row of the evidence table (§3). If a pillar could not be pulled, its row says so and gives the reason. A missing pillar is never dropped silently.

## Why this exists

TTWO, 2026-11, two days before an earnings print that came ten days before a major product launch. The first read was options-led: IV term structure, dealer gamma and block flow were pulled in full, while the other pillars were filled from search snippets. Three claims did not survive a data check.

- **Retail sentiment was stale.** "Retail is crowded long" rested on Stocktwits readings quoted in articles that were two months old. The live symbol page showed a bullish score of 63 and **normal** message volume. Retail was positive but not saturated, which removed one of the bear arguments.
- **A block was overstated.** A $3.3M LEAPS call cluster was called bullish positioning. Open interest the next day rose by only about 430 contracts, so about $1.4M was new. The rest was crossed or closed.
- **The fundamental question was not checked.** What the print would be judged on, whether the full-year bookings guide would be raised or held, was never compared with estimates or the prior guide.

The structure held up after the check. The confidence did not, and two of the bear arguments had been built on the weakest data in the read.

## 1. Horizon decides the weights

Name the holding window first. The pillars stay the same, but their weights change.

| Horizon | Heaviest pillars | Lighter |
|---|---|---|
| Intraday to expiry (0–5 days, no event) | Tape and options, macro tape that day | Fundamentals |
| Event trade (earnings, launch, FDA, deal vote) | News and catalyst clock, fundamentals (what the event is judged on), options pricing of the event | Retail, unless saturated |
| Swing (2–8 weeks) | Fundamentals and estimate revisions, macro regime, retail saturation | Single-day flow |
| LEAPS or stock replacement | Fundamentals, valuation vs history, macro regime | Tape |

"Tape > opinion > DCF" (Core Principle 1) still holds for short-term trades. Tape gets more weight on a short horizon, but it still needs the other pillars.

## 2. The five pillars

### Pillar A — Tape and options positioning

**Question:** How is the stock trading, and how are positions placed around it?

**Minimum check:**
- Price vs the last 5–20 sessions (trend, range, gap levels).
- Volume vs its own average.
- IV level, IV rank and term structure.
- Implied move for the event.
- Net premium (5-day, not one day).
- Dealer gamma regime and walls.
- Any block that drives the thesis.

**Sources:** Tier 0 UW → TradingView MCP → reader, as set out in [`../SKILL.md`](../SKILL.md) → Data Access. Mechanics live in [`unusual-whales.md`](unusual-whales.md), [`gamma-framework.md`](gamma-framework.md) and [`commands/daily.md`](commands/daily.md).

**Traps:**
- A block is a lead, not a position, until the next day's open interest confirms it opened. Filter multi-leg share first ([pitfall 32](pitfalls/32-multi-leg-share-before-block-direction.md)).
- One order is not smart money ([pitfall 02](pitfalls/02-single-flow-not-smart-money.md)).
- Options flow is dealer positioning, not retail money ([pitfall 17](pitfalls/17-dealer-flow-not-retail.md)).
- Settlement plumbing carries no opinion ([pitfall 35](pitfalls/35-mechanical-volume-not-opinion.md)).

### Pillar B — News and catalyst clock

**Question:** Why did the stock move recently, and what dated events fall inside the holding window?

**Minimum check:**
1. **Attribution.** For every session in the last 5–10 that moved more than about 1.5× ATR, match one dated headline to that day's bar, or write "no catalyst found". The headline's timestamp has to fit the bar. A story published after the gap did not cause the gap.
2. **Forward clock.** List every dated event inside the window: earnings (date and session), product launches, guidance or investor days, regulatory decisions, index rebalances, lock-ups, conferences, and the macro prints from Pillar E.
3. **Who is saying what.** Most recent analyst actions (target and rating changes, with dates) and the issuer's own last statement on the thing the market cares about.

**Sources:**
- Company IR for transcripts and press releases.
- UW earnings calendar and analyst ratings (`get_earnings_history`, `get_analyst_ratings`, `get_market_events`).
- Cited web news for attribution.
- EDGAR for anything the company filed.
- TradingView `financial_news` only when its Marketaux token is configured. It returns an error without one, so fall back instead of retrying.

**Freshness rule:** Every headline carries its publish date. A search summary that mixes dates from different years is not evidence until each item is dated. "Found no news" is not the same as "there was no catalyst". Say which one it was.

### Pillar C — Fundamentals: what the event and the stock are judged on

**Question:** What numbers does the market grade this name on, what is already expected, and which way are expectations moving?

**Minimum check:**
1. **The scorecard metric.** Name it: bookings, guide, gross margin, ARR, units, backlog. Then give its consensus, the company's own guide and any whisper number, each with its source. The bar the stock is graded against is the buy-side bogey, not consensus. With no bogey from the user, write "bar unknown", finish the read, treat any beat/miss call as provisional, and ask at the end which bar they use. Check consensus against the last guide range, since a figure below it is stale ([pitfall 41](pitfalls/41-grade-against-the-bogey.md)).
2. **Revision direction.** Are estimates for the next quarter and next year rising or falling over the last 30–90 days? Report the direction, the level and whether it is speeding up ([pitfall 29](pitfalls/29-second-derivative-not-level.md)).
3. **Reaction history.** The last 4 earnings reactions (T+1 close to close) against the implied move each time, and their signs.
4. **Valuation context in one line.** Forward multiple vs the name's own 1–3 year range and against 2–3 peers. This is context, not a DCF.
5. **Balance sheet only when it matters:** dilution (ATM programs, converts), cash runway, debt maturities inside the window.

**Sources:** UW (`get_company_forward_earnings_estimates`, `get_income_statements`, `get_fundamental_breakdown`, `get_earnings_history`), company IR (transcripts, decks, guidance) and EDGAR for the primary filing.

**Rule:** State what the market already implies before calling the outcome bullish or bearish ([pitfall 28](pitfalls/28-macro-right-trade-wrong.md), Core Principle 9). "Beat expected" is not a thesis when the implied move is 9%. The thesis is the gap between the likely print and the bar that is priced in.

### Pillar D — Retail sentiment and crowding

**Question:** How positioned and how loud is the retail side right now, and is it saturated?

**Minimum check:** Both **level** (bullish or bearish score) and **activity** (message volume against the name's normal). Saturation needs both: a high score with normal volume is a supportive retail base, not a crowded trade. Add the options footprint: short-dated OTM call share, small-lot ask-side call volume vs average, and same-week weeklies bought into an event.

**Sources, in order:**
1. **Stocktwits symbol page through a browser tool** (`https://stocktwits.com/symbol/<TICKER>`): open it in whatever browser the session has and read the page's visible text (in the Claude desktop app, `get_page_text`; in Codex, its browser tool). It shows the sentiment score, its label and a message-volume label (for example "Normal Msg Vol"). A plain page fetch (`WebFetch`, `curl`) gets **403** on the symbol page and on Stocktwits news articles, so do not treat that 403 as "no data". If the session has no browser tool, go to item 2 and write "no browser tool in this session" in the Pillar D row.
2. The options-footprint proxy above. Label it a proxy ([pitfall 17](pitfalls/17-dealer-flow-not-retail.md)).
3. Reddit and X when reachable. They often are not, so say so.

**Freshness rule:** A retail reading has to come from the current session or the last one. A reading quoted in an article carries the article's date and is reported as history ("extremely bullish in late August"), never as the current state.

**How to use it:** Retail saturation is a fade input only when level and volume are both extreme **and** the price has run into the event ([pitfall 20](pitfalls/20-post-earnings-momentum-vs-fade.md) exhaustion test; [`price-action-framework.md`](price-action-framework.md) float composition). Bullish retail with normal volume adds no edge in either direction.

### Pillar E — Macro and market regime

**Question:** Will the market and the sector carry this name through the window, or drag it?

**Minimum check:**
1. **Market tape.** SPX and NDX trend and breadth today and over the last 5 sessions, and the VIX level and direction.
2. **Sector and peers.** A one-row peer table for the same session, and the sector ETF over 5 and 20 days. Is the move the name's or the sector's?
3. **Macro calendar inside the window.** CPI, PCE, NFP, FOMC (decision plus press conference), major Treasury auctions, and peer earnings that set the tone for the name.
4. **Sensitivity.** The name's beta or correlation to the driver that currently matters (rates, USD, AI capex, consumer). One line is enough.

**Sources:**
- UW: `get_market_tide`, `get_market_sector_tide`, `get_market_etf_tide`, `get_market_events` (market and economic events calendar).
- TradingView MCP: index and ETF quotes (`yahoo_price`, `market_snapshot`) and the pre/after-market print.
- TradingView desktop reader: index futures, including 夜盘 (overnight futures). With the reader down, the futures row says so.
- FRED for rates, breakevens and liquidity series.
- [`macro-framework.md`](macro-framework.md): mode D "pre-trade consult" when the macro view is part of the thesis, and [pitfall 22](pitfalls/22-yields-not-causal.md) before calling yields the cause.

**Rule:** If a macro print falls inside the holding window, state it in the read even when the thesis is single-name. An event trade that settles the day after CPI carries two events.

## 3. Synthesis — the evidence table

Fill this before choosing a structure:

| Pillar | Reading (with date and session) | Direction | Freshness | Weight for this horizon |
|---|---|---|---|---|
| A. Tape / options | IVR 100, front IV 83%, 5-day net premium −$1.7M, positive gamma 200–240 | Neutral, vol rich | 11/6 close | Medium |
| B. News / catalysts | Earnings 11/9 after close, launch 11/19; +7% on 11/4 matched to a preorder estimate | Bullish into launch | Dated | High |
| C. Fundamentals | Guide held last quarter; reacted negatively in 3 of the last 4 prints | Two-sided | Last 4 prints | High |
| D. Retail | Stocktwits 63 bullish, normal volume | No edge | Live 11/7 | Low |
| E. Macro | (sector, index, macro calendar) | … | … | … |

Then:

1. **Name the conflicts.** Write a sentence for any two pillars that point opposite ways and say which one this horizon trusts more, and why. Agreement across three independent pillars counts for more than any single strong pillar.
2. **Score the bull-conviction count from the table** ([`strategies.md`](strategies.md)). Each checklist item maps to a pillar: channel checks and new information → B and C; thematic re-rate → B and E; drawdown and reaction history → A and C; back-month flow → A; short interest → A and D; implied move vs realized → A and C. Do not score an item from a pillar you did not pull. Score it 0 and say so.
3. **Build the scenarios from the pillars.** Each base, bull and bear scenario names the pillar that would trigger it ("guide raised" is C, "launch delay" is B, "CPI hot" is E).
4. **Write signposts per pillar.** At least one falsification signpost should come from a non-options pillar.

## 4. Missing pillars

- **A market-data number** (price, IV, estimates, macro print) that should come from a tier that is down follows Data Access step 3 ("Source first") in [`../SKILL.md`](../SKILL.md). Finish the other pillars either way.
- **A qualitative pillar** (news, retail) can be filled from a cited, dated web source. Mark it "secondary source" in the Freshness column.
- **Unavailable** (for example, Reddit unreachable): keep the row, write "not available — <reason>" and lower the confidence of any conclusion that would have leaned on it.

## Related

- [`../SKILL.md`](../SKILL.md): Hard Rule 4 makes this table mandatory for a single-stock direction or structure call.
- [`commands/analysis.md`](commands/analysis.md): preflight step 5 runs this framework.
- [`commands/daily.md`](commands/daily.md): Step 8 adds a short news and macro context line to the daily state read.
- [`strategies.md`](strategies.md): bull-conviction count and structure selection, which consume the table.
- [`macro-framework.md`](macro-framework.md), [`price-action-framework.md`](price-action-framework.md), [`unusual-whales.md`](unusual-whales.md).
