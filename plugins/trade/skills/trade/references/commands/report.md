---
type: Command Reference
title: "/trade report [tickers | basket]"
description: Today's capital-flow / 资金流向 read for one or more names — retail / 大单 / institutional proxied from options premium-flow (Unusual Whales direct when subscribed, a coarser TradingView proxy otherwise), mapped to a comparison table + cross-section synthesis. Read-only, not investment advice.
tags: [command, report, capital-flow, money-flow, options-flow, funds-flow]
generated: { by: "project:slash-trade", at: "2026-12-23T18:00:00Z" }
---

# /trade report &lt;tickers | basket&gt;

A daily **capital-flow / 资金流向** read across one or more names: who is buying vs selling today, split as a **散户 / 大单 / 机构** proxy, plus the price/volume context — rendered as a comparison table with a cross-section synthesis.

Runs whenever the user invokes `/trade report ...`, or asks for 资金流向 / 流入流出 / 净流入·净流出 / 散户·大单·机构 / capital flow / money flow / "who's buying" across a name or a basket.

> **Read the 口径 (data-source reality) FIRST — and state it in every reply.** There is **no** stock-side "retail / large-order / institutional daily net inflow" feed available here. The moomoo / Futu three-layer stock flow needs a logged-in **FutuOpenD gateway + the `futu-api` SDK** (`get_financial_unusual`) — env-gated and usually not running. So this command builds the read from **options premium-flow** as the proxy:
>
> - **大单 / 机构 (smart money)** ← options `bullish/bearish premium`, net call/put premium, ask-vs-bid volume, and big-ticket flow alerts. Real institutional/large positioning shows up in options $ first.
> - **散户 (retail)** ← news-headline tone (a *weak* proxy, not $ flow; coverage is thin on small / niche names).
> - **机构 stock-side daily net flow** ← **not a net-flow feed.** With a UW key you *do* get the off-exchange print tape (`/api/darkpool/{t}`, `/api/stock/{t}/stock-volume-price-levels`) — size, price, and off-vs-lit split — but prints carry **no aggressor side**, so it is block *activity* at price levels, not signed institutional inflow. Without UW there is nothing here but quarterly 13F `ownership`. Either way, say which one you have; don't fabricate a signed number.
>
> If the user wants the *true* moomoo three-layer stock flow, point them to the Futu path: `pip install futu-api` + start FutuOpenD on `127.0.0.1:11111` (you can install the SDK but cannot log in their gateway). See `futu-capital-anomaly` skill.

## Arguments

- **Explicit tickers** (space- or comma-separated): `report COHR LITE MU` → run those.
- **A sector / theme word** (e.g. "光" / optical, "存储" / memory, "光模块+存储"): pick the liquid US-listed names with listed options that define the theme (about 4–8), run the report on them, and print the list under the source line as the assumed basket, so the user can add or drop names. The market is always US, because the read is built on US options flow. If the user's knowledge dir or an earlier run in this session already defines a basket for the theme, reuse it so the breadth counts stay comparable. Ask first only when the word names two unrelated sectors and the choice would change most of the names. Group the output by basket.
- **Optional date**: default **today**. The endpoints return the latest session; if the user names a date, pass it through where the endpoint supports `date=`.
- Mixed baskets → render one table per basket so the cross-section reads cleanly.

## Workflow

### 1. Resolve the data path

**Check Unusual Whales first** — run the availability gate in [`../unusual-whales.md`](../unusual-whales.md) §1 (UW MCP in session, else `UNUSUAL_WHALES_API_KEY` from env → repo-root `.env` → the knowledge dir's repo `.env`).

- **UW reachable → use §2a.** Signed premium aggregates, intraday ticks and the dark-pool layer.
- **No UW key and no UW MCP, or UW is configured but its calls fail** (after ruling out the User-Agent 403 in [`../unusual-whales.md`](../unusual-whales.md) §5) **→ use §2b (TradingView fallback) without asking.** Unsigned volume and unusual-activity only — no bid/ask-side premium, so the 大单/机构 direction is much weaker. Say so in the source line, with the reason UW was not used.
- **One dataset is not on the plan** (a scope or entitlement error, same §5) → mark that column n/a, say why, and continue on §2a with the rest.
- **§2b is needed and is unavailable too** → follow [`../../SKILL.md`](../../SKILL.md) → Data Access step 3.
- Either way: for more than ~3 tickers, batch them in one small script (loop + aggregate) rather than dozens of separate calls. **State in the reply which path produced the numbers** — the two are not interchangeable in resolution or coverage.

### 2a. Pull, per ticker — Unusual Whales path (preferred)

`GET https://api.unusualwhales.com/api/...` with `Authorization: Bearer $UNUSUAL_WHALES_API_KEY` **and** `UW-CLIENT-API-ID: 100001`.

**Scope of the pull.** Rows 1, 2, 3, 6 and 7: once per ticker. Row 5: one call per ticker, stating the time window the prints cover; page back only when the user asks about dark pool specifically. Row 8: once per run. Row 4: only for a name whose individual block the reply will rank or read direction from, and before doing so.

| # | Endpoint | Gives | Use for |
|---|---|---|---|
| 1 | `/api/stock/{t}/options-volume` | daily aggregate (`bullish_premium`, `net_call_premium`, ask/bid-side volumes, avg volumes, OI) | **核心** — 大单/机构 direction |
| 2 | `/api/stock/{t}/net-prem-ticks` | 5-min intraday series: `net_call_premium`, `net_put_premium`, `net_delta`, ask/bid-side volume | **intraday shape** — morning-vs-close accumulation or distribution, which the daily aggregate flattens |
| 3 | `/api/stock/{t}/flow-alerts` or `/api/option-trades/flow-alerts?ticker_symbol={t}&min_premium=50000` | big tickets, each carrying `has_multileg` / `has_singleleg` / `has_sweep` / `has_floor`, `total_ask_side_prem` vs `total_bid_side_prem`, `volume_oi_ratio`, `iv_start`→`iv_end` | 大单 detail — the per-alert `has_multileg` flag is the pitfall-32 filter applied at the print level |
| 4 | `/api/option-trades/multi-leg` (+ `/multi-leg/{id}/legs`) | spread packages and their legs | **Run before ranking any block** — pitfall 32; here the de-contamination is exact, not a share estimate |
| 5 | `/api/darkpool/{t}` | off-exchange prints: `size`, `price`, `premium`, `executed_at`, `nbbo_bid`/`nbbo_ask`, `market_center` | the off-exchange block layer; direction is an **inference** from print vs NBBO — label it. One call returns at most 500 prints, newest first, which covers only the last two to three hours of the session for a liquid large cap. Page back with `older_than=<earliest executed_at>`, or state the window the prints cover |
| 6 | `/api/stock/{t}/ohlc/1d` (or the TradingView MCP quote) | day % change | 涨跌%. Rows come newest first with up to four per date (`ov` / `pr` / `r` / `po`): keep `market_time = r` and compare the two newest. See the OHLC trap in [`../unusual-whales.md`](../unusual-whales.md) §6 |
| 7 | `/api/stock/{t}/info` | `next_earnings_date`, `announce_time` (pre/postmarket), `beta`, `sector`, `avg30_volume` | 财报日 + basket context |
| 8 | `/api/market/market-tide` | market-wide net call/put premium series | the cross-section backdrop — is the name moving with or against the tape |

Values arrive as **strings** — cast before arithmetic and before sorting. `net-prem-ticks` `tape_time` is UTC; `market-tide` timestamps are ET-with-offset. See [`../unusual-whales.md`](../unusual-whales.md) §6.

**散户 tone** — UW serves headlines (`/api/news/headlines`) but no sentiment scoring. Score the tone from the headlines and the TradingView MCP `financial_news` / `market_sentiment` readouts, and label it as headline tone, not $ flow. If neither returns anything for the name, drop the retail line and say why.

### 2b. Pull, per ticker — TradingView fallback (no UW)

| # | Source | Gives | Use for |
|---|---|---|---|
| 1 | TradingView MCP `stock_options_chain` | per-strike call / put volume and OI for the near expiries | call/put volume ratio and where the volume sits — **unsigned** (no ask vs bid side) |
| 2 | TradingView MCP `stock_options_unusual_activity` | contracts trading well above their OI / average | 大单 *activity* — not direction |
| 3 | TradingView MCP `yahoo_price` (Yahoo symbol, one name per call) | last close and day change | 涨跌% |
| 4 | TradingView MCP `financial_news` / `market_sentiment` (need `MARKETAUX_API_TOKEN`) | headlines and a tone readout | 散户 tone proxy |
| 5 | Company IR / SEC EDGAR | earnings date | 财报日 |

On this path the net-premium, net call / put premium and 盘口 columns are left out: the feed has no aggressor side, and the reply says so once. Classify only on price + volume (against its average when the feed returns one) + unusual activity, and cap the verdict at 🟡 for a name that rose and ⚪ for a name that fell, because no flow sign is available to confirm either. Mind market-holiday gaps when computing "vs prior close" (e.g. Juneteenth → prior trading day is not yesterday).

**flow-alerts truncation — do not ignore (UW path):** the call caps at `limit`. When a name returns exactly the limit, there are *more* big tickets than you fetched, so your call/put **counts and summed premium are truncated** — use them only as an *activity* signal and take **direction from `options-volume`** (the complete aggregate). If you bound coverage this way, say so.

### 3. Derive the per-ticker metrics

The metric definitions below use the UW fields (row numbers cite the **2a** table). On the TradingView path, compute 涨跌%, the call/put volume ratio and 财报日, add 放量倍数 only if the feed returns an average, and leave out the signed columns.

- **涨跌%** — from #6 (2b: #3).
- **净期权流向 (牛−熊)** = `bullish_premium − bearish_premium` ($). Positive = net bullish smart-money $.
- **净 Call 权利金 / 净 Put 权利金** = `net_call_premium` / `net_put_premium`. **Sign matters**: positive = net *bought* (ask-side); **negative call premium = calls net SOLD** (bearish/distribution).
- **放量倍数** = `call_volume / avg_30_day_call_volume` (and puts). <1 = below average / quiet.
- **盘口** — `call_ask_side` vs `call_bid_side` (ask>bid = aggressive call buying); same for puts (put ask>bid = put buying). Cross-check it agrees with the premium signs — that agreement IS your adversarial check.
- **财报日** — `next_earnings_date` and `announce_time` (pre/postmarket) from #7 (2b: #5).
- **日内形态 (UW path only)** — from #2 `net-prem-ticks`: where in the session the premium arrived. A daily aggregate that is bullish only because of the first 15 minutes is a different fact from one that builds into the close; say which. Read the *derivative* per [`../parent-order-flow-framework.md`](../parent-order-flow-framework.md).
- **暗池 (UW path only)** — from #5: off-exchange premium **in the window pulled** (state the window), largest prints, and whether they printed above or below the NBBO midpoint. **Activity at price levels, not signed flow** — never sum it into the net-flow number.

### 4. Classify each name (聪明钱判定)

| Label | Trigger |
|---|---|
| 🟢 **多头确认** | price up **and** net flow bullish (牛>熊) **and** calls net bought (net_call_prem>0, call ask>bid) **and** puts net sold — ideally with call volume ≥ ~1× avg (放量). Clean, confirmed long. |
| 🔴 **背离 / 派发** | **price up but options bearish** — calls net SOLD (net_call_prem<0, call ask<bid) and/or 熊>牛. The "价涨期权背离" tell; the relative weak name. |
| 🟡 **价拉·期权没跟** | price up but options **light** (volume << avg) and net flow ~flat. Momentum not yet confirmed by smart money — needs follow-through. |
| 🔻 **空头确认** | price down **and** net flow bearish (熊>牛) **and** calls net sold and/or puts net bought. Confirmed weakness. |
| 🔵 **跌·期权承接** | price down but net flow bullish (calls net bought and/or puts net sold). Dip buying or put selling into weakness; unconfirmed until price stops falling. |
| ⚪ **混合** | no other row fits, or the signs disagree. State the signs and give no verdict. |
| ⚖️ **双押 / 事件** | **both** call and put premium strongly net-bought **and** earnings within ~1–2 weeks → earnings straddle positioning. **Don't read the big "inflow" as single-direction conviction.** |

⚖️ takes precedence over every other label.

Always flag **earnings proximity** (财报日): a name reporting in days explains two-sided premium; a name reporting weeks out gives a *cleaner* directional read.

### 4b. Read the basket as a whole (confirmation breadth)

When four or more names in one basket move the same way on the day, the per-name labels add up to a separate fact: **how much of the price move the options flow sponsored.** A sector day where every name rises can be broad buying, or a rally that holders are using to hedge and sell. Before the synthesis:

1. **Price breadth.** Count the names that moved with the basket.
2. **Confirmation breadth.** Of those names, count the ones whose flow confirms the move: 🟢 when the basket rose, 🔻 when it fell. Leave ⚖️ names (earnings within ~2 weeks) out of both the count and the denominator. This count needs the UW path; on the TradingView path give the price breadth only and say flow confirmation is not available.
3. **Split the 🔴 names by mechanism.** Each one says something different:
   - **Overwriting or premium selling.** Net call premium and net put premium are both negative, with bid-side volume heavy on both. Holders are selling upside into strength. That is supply at higher prices, not a directional short.
   - **Protection bought into the rally.** Net put premium is positive and put ask-side volume beats bid-side volume on an up day.
   - **Plain divergence (价涨期权背离).** Calls are net sold and puts are flat.
4. **ETF against its constituents.** If the basket has an ETF (sector or theme), compare its call-volume multiple with the constituents'. When the ETF's calls trade at several times their 30-day average while the single names are written or hedged, the chase is in the wrapper. The larger single-name money is protecting into it.
5. **Timing.** From `net-prem-ticks`, note where each name's net call premium arrived: the first 90 minutes or after 14:00 ET. Bullish flow concentrated at the open and followed by call selling or put buying into the close is weaker than flow that builds through the session.

The mechanism split (step 3) and the table below are for a basket that rose. For a basket that fell, report the price breadth, the 🔻 and 🔵 counts and the timing, and do not assign a basket state.

| Basket state | Read |
|---|---|
| Wide price breadth, confirmation ≥ ~2/3, flow builds through the session | Broad and sponsored. |
| Wide price breadth, confirmation ≤ ~1/3, 🔴 names are mostly overwriting or put buying, ETF call chase | **Price-only rally, distribution lean (派发倾向).** The move is being used to hedge or to sell supply. |
| Wide price breadth, most names 🟡 on light volume | Unconfirmed. Wait for a second session. |

Name both groups. The confirmed names are the relative leaders if the tape turns; the hedged and written names are the first candidates to give the move back.

**This is a one-session state read, not a signal with a measured edge.** It has no backtest behind it, and one session's split can reverse the next day. Present it as a lean and state the test that settles it. Usually that is the next down day for the basket: the hedged names should fall the most and the confirmed names should hold. Check that test on the next run. The same split on two or more consecutive sessions carries more weight than one.

> Example (2026-12-08, cybersecurity basket, not graded when written): the day after a sector-wide open-high / close-low reversal, all six single names rose 3.5–9.6% and the software ETF rose 3.9%. Two were 🟢 and one 🟡. The three 🔴 names showed all three mechanisms: overwriting (calls −$11.1M and puts −$4.9M net, bid-side heavy), put buying (+$4.5M net put premium, put ask 7.8k vs bid 4.2k), and call selling after 14:00. The cyber ETF's call volume ran 7.5× its 30-day average.

### 5. Output

- **Source line first**: each number's source and session, per [`../../SKILL.md`](../../SKILL.md) → Data Access, so the reader knows which 口径 they're reading.
- **One table per basket**. On the UW path, columns: `Ticker | Chg% | Net options flow (bull−bear, $M) | Net call $M | Net put $M | Call vol / 30d | Bid-ask skew | Smart-money verdict`. Premiums in `$M`, one decimal. On the TradingView path use `Ticker | Chg% | Call vol / put vol | Unusual activity | Earnings date | Verdict`, and say once above the table that this feed has no buyer/seller side, so signed premium is not available.
- Then a **cross-section synthesis**: who's the clean long, who's diverging/distributing, who's price-only-unconfirmed, who's event-driven; and the **basket vs basket** comparison if more than one.
- For a basket of four or more names that moved together, a **confirmation-breadth line** (§4b). Basket up: price breadth, confirmed count, the 🔴 names by mechanism, the ETF-versus-constituents comparison, the lean, and the test that settles it. Basket down: price breadth, the 🔻 and 🔵 counts, and the timing, with no basket state.
- A **retail (散户) news-sentiment** line: counts + tone, with the thin-coverage caveat.
- **On the UW path**, add two lines the TradingView path cannot produce: the **intraday shape** (when in the session the premium arrived) and the **dark-pool** layer (off-exchange premium in the stated window + largest prints vs NBBO), each with its caveat.
- **Respond in the user's language** (see `SKILL.md` User Profile — the report is chat output; only git-tracked files stay English). The 散户 / 大单 / 机构 taxonomy keeps its Chinese names as domain terms — gloss them (retail / block / institutional) on first use when replying in English.

## Constraints

- **Read-only.** This is data presentation, never a trade recommendation, price target, or buy/sell call. Close with a one-line not-investment-advice note in the user's language.
- **State the 口径 every time, in one or two sentences**: which data path (UW direct vs TradingView proxy), and that 大单/机构 is an options-flow proxy and 散户 is headline tone, not stock-side net flow. Add these only when they apply, for the names they affect: dark pool is unsigned block activity (when a dark-pool figure is shown); flow-alerts truncation (when a call returned exactly its limit); two-sided earnings flow is not single-direction (when a name is labelled ⚖️).
- **A single big order ≠ smart money** — read the *aggregate* premium, not one print. See [`../pitfalls/02-single-flow-not-smart-money.md`](../pitfalls/02-single-flow-not-smart-money.md).
- **Options flow is dealer-/positioning-driven, not "retail money"** — see [`../pitfalls/17-dealer-flow-not-retail.md`](../pitfalls/17-dealer-flow-not-retail.md).
- **Don't fabricate** numbers or a retail/institutional split the feed doesn't provide. If an endpoint errors or a name has no listed options, say so for that name and continue.
- This is a **read**, not the full structure flow — if the user then wants to *act* (size, pick a structure, model P/L), route to [`analysis.md`](analysis.md) and run the three-axes / bull-conviction checks there.

## Related

- [`../unusual-whales.md`](../unusual-whales.md) — the tier-0 data path: availability gate, auth headers, endpoint whitelist, entitlement gaps, field traps.
- [`../pitfalls/32-multi-leg-share-before-block-direction.md`](../pitfalls/32-multi-leg-share-before-block-direction.md) — **read before ranking any block by premium**: spread legs print full premium with their own aggressor side, so an unfiltered tally manufactures a net direction that isn't there (a real case sign-flipped +$68.9M to $0.0M). Filter on `multi_leg_volume` and `stock_multi_leg_volume`.
- [`../pitfalls/02-single-flow-not-smart-money.md`](../pitfalls/02-single-flow-not-smart-money.md) — one institutional order isn't edge.
- [`../pitfalls/17-dealer-flow-not-retail.md`](../pitfalls/17-dealer-flow-not-retail.md) — options flow is dealer hedging, not retail direction.
- [`../pitfalls/20-post-earnings-momentum-vs-fade.md`](../pitfalls/20-post-earnings-momentum-vs-fade.md) · [`../pitfalls/21-event-iv-vs-demand-iv.md`](../pitfalls/21-event-iv-vs-demand-iv.md) — pull flow + check the catalyst clock before any "fade / IV crush" call.
- [`../parent-order-flow-framework.md`](../parent-order-flow-framework.md) — the interpretation layer: map the flow read + trend + volatility into a named state (吸筹 / 派发 / 承接 / 风险释放) when the user asks *what the flow means*, not just what it is.
- [`../gamma-framework.md`](../gamma-framework.md) — when asked for dealer positioning, add GEX from UW `/api/stock/{t}/gex-levels` or `/api/stock/{t}/greek-exposure`. There is no GEX source without UW; say so.
- [`analysis.md`](analysis.md) — when the read turns into an actual trade decision.
