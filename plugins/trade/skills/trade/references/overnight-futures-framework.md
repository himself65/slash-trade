---
type: Framework
title: Overnight Index-Futures Framework (夜盘 read)
description: Answering "what is driving NQ/ES right now" during the Globex overnight session — tape vs prior settle, the three-complex divergence read, the catalyst clock, attribution discipline, and scenario output. Includes data-source caveats for the TradingView and Unusual Whales stack.
tags: [overnight, globex, nq, es, index-futures, macro, divergence, catalyst-clock, session-structure, data-freshness]
generated: { by: "project:slash-trade", at: "2026-12-23T18:00:00Z" }
---

# Overnight Index-Futures Framework (夜盘 read)

How to answer "今天/现在哪里在影响 NQ 夜盘" — a *market-level* attribution read, distinct from single-name analysis. Output is always: current tape → ranked drivers with numbers → catalyst clock → base/bull/bear scenarios keyed to levels.

---

## 0. Session clock (all ET)

| Window | What is live |
|---|---|
| 18:00 open (Sun–Thu) | Globex reopens; the prior daily settlement is the anchor (ES / NQ settle at 16:00, so it is not the 17:00 last trade) |
| Asia, US daylight time (Mar–Nov) | JP data 19:30 / 19:50; **cash live**: Tokyo and Seoul 20:00–02:30, HK 21:30–04:00 |
| Asia, US standard time (Nov–Mar) | JP data 18:30 / 18:50; **cash live**: Tokyo and Seoul 19:00–01:30, HK 20:30–03:00 |
| Korea corporate releases (SK Hynix, Samsung) | Convert the announced KST time. 08:00–09:00 KST = 19:00–20:00 ET in US daylight time, 18:00–19:00 in standard time. 15:00–16:00 KST = 02:00–03:00 in daylight time, 01:00–02:00 in standard time. |
| 03:00–09:30 | Europe cash + ECB (decision days: statement 08:15, press conference 08:45) |
| 08:30 | US data block (claims, CPI, etc.) — still "overnight" for positioning purposes |
| 09:30–16:00 | RTH; ES / NQ daily settlement at 16:00 (13:00 on shortened days); trading runs to 17:00; 17:00–18:00 maintenance break |

Asia does not observe daylight time. Convert from the local clock for the date in question (Tokyo and Seoul cash 09:00–15:30, HK 09:30–16:00), and check for a local holiday. In the weeks when only one of the US and Europe has changed its clocks (from the second to the last Sunday of March, and from the last Sunday of October to the first Sunday of November), European times, including the ECB, are one hour later in ET.

Foreign catalysts land **inside** the US night: a "7/22 KST" earnings date means tonight for the US session. Always convert before saying "no catalysts tonight."

## 1. Tape first

- NQ now vs **prior settle** (= live price − change on the quote), overnight high/low, and the path (grinding vs one-shot gap). A −0.3% drift and a −0.3% news gap are different animals.
- Compare with the prior **cash** session: a big RTH rally + flat/slightly-red overnight = digestion, not reversal. Don't narrate a −0.25% give-back as "selling off."
- Sample the trend with ≥2 points before calling direction (same rule as the MU after-hours lesson — one snapshot is not a trend).

## 2. The three-complex divergence read (core signal)

Read three groups against each other; the *divergence pattern* is the attribution:

| Pattern | Read |
|---|---|
| NQ↓ while gold/silver/oil↑ (DXY firm) | **Inflation/energy/geopolitics drag** on duration, not broad risk-off |
| NQ↓ while Asia cash (KOSPI/Nikkei) rips | Drag is **US-specific** (tariffs, US politics, US rates) — Asia bid limits downside |
| NQ↓, Asia↓, gold↑, oil↓ | Genuine **growth scare / risk-off** |
| NQ↑ with oil↑ + gold flat | Risk-on with a cyclical tint; don't over-read |
| Everything up, VIX crushed | Pre-event complacency — check what event is being front-run (§3) and note protection is cheap |

- Complexes: (a) equity futures NQ/ES/YM/RTY; (b) safe-haven/inflation: gold, silver, WTI/Brent, DXY, ZN; (c) live Asia cash: Nikkei, KOSPI, HSI (HK often diverges from JP/KR on China-specific fear — say which Asia).
- KOSPI/Nikkei fading from session highs while NQ drifts = the "Asia floor" thinning intra-night. Re-check mid-session; a read taken in the first two hours of Asia cash expires before the Tokyo / Seoul close.

## 3. Catalyst clock

- Next 24–72h: high-impact macro prints (High everywhere + Medium US), mega-cap earnings (amc/bmo), central-bank decisions/pressers, **and foreign prints converted to ET** (§0).
- Flag what already dropped tonight (actual vs estimate) — a beat that Asia is trading on right now is a live driver, not a future one.
- **Fed blackout awareness**: in the ~10 days pre-FOMC there are no Fed speakers to counter a hawkish/dovish narrative — narratives run unopposed. Note it explicitly when a rate story is moving the tape.
- Un-dropped binary inside the night (e.g., a Korea-morning memory print) = open gap risk both ways; the pre-positioning (KOSPI front-running) is itself a driver.

## 4. Attribution discipline

- **Every driver needs a number and, ideally, a headline.** "Oil +1.1% to $85.3 on the 11th night of strikes (20:26 ET headline)" is attribution; "risk-off sentiment" is not.
- **Yields are a coincident reading, never the cause** — find the underlying driver (inflation print, supply, tariffs, geopolitics). See [`pitfalls/22-yields-not-causal.md`](pitfalls/22-yields-not-causal.md).
- Cross-verify anomalous prints before publishing them: a ±5% Asia index change on a quote feed gets checked against daily history (is the regime actually that volatile?) before it appears in the analysis. It was real for KOSPI in July 2026; it will not always be.
- Rank drivers (usually 2–3) by evidence weight, and say which one the *current* tape is obeying when they conflict (e.g., Asia chip euphoria vs war-premium oil → NQ obeys the oil leg).

## 5. Output: scenarios keyed to levels

Base/bull/bear with probabilities summing to 100%, each keyed to: prior settle, overnight high/low, round numbers, and the specific pending catalysts from §3 as the branch conditions. Include the "what would flip this" trigger per branch. VIX level + event density is worth one closing line (cheap vs expensive protection) — as observation, not advice.

---

## Data-source caveats (this stack, verified 2026-07; TradingView MCP row revised 2026-12-11)

| Source | Caveat |
|---|---|
| TradingView desktop reader (`finance-data-providers:tradingview-reader`) | **The only in-stack source for live 夜盘 quotes**: `quote` on `NQ1!` / `ES1!` (exchange `CME_MINI`; live overnight when checked 2026-10-22), and `screener --market futures` for the cross-complex scan (from the reader's command reference; not yet run for this framework). Continuous-contract (`1!`) symbology; no bid/ask depth. Needs the desktop app on its debug port. If the port is down, the relaunch **closes the user's charts**, so don't do it mid-session without asking. |
| TradingView MCP (`finance-data-providers:tradingview-mcp`) | **No futures tools.** See [`data-access.md`](data-access.md) for older builds that still list them. `yahoo_price` on a Yahoo futures symbol (`NQ=F`) is untested here; if tried, check the quote's timestamp before calling it live. What the MCP still gives overnight work: `market_snapshot` and `yahoo_price` for cash indices, ETFs and FX. **Single-stock prices are not live overnight**: `stock_extended_hours` (Yahoo) stops at 20:00 ET and resumes at 04:00 ET (verified 2026-10-22). |
| No live futures source | Reader down and no older MCP build that serves futures: give the driver read from what is up (cash indices, ETFs, FX, headlines, the catalyst clock), mark the futures price as missing, and follow Data Access step 3 ("Source first") in [`../SKILL.md`](../SKILL.md). The options to offer are the reader relaunch, or a named outside source such as their broker's futures quote. Never present a cash close or an ETF print as the futures quote. |
| Unusual Whales `/api/futures/*` | **Candles work** (verified 2026-11-12, after returning HTTP 500 on 2026-08-11) on the Advanced tier or with the futures add-on: `{contract}/candles` at 1m / 5m / 1d with full 23-hour sessions. Use them for session highs and lows and the level map ([`commands/levels.md`](commands/levels.md)). Live quotes and the cross-complex scan come from the TradingView desktop reader. |

Related: [`price-action-framework.md`](price-action-framework.md) (why the same headline lands differently), [`gamma-framework.md`](gamma-framework.md) (if the question turns into an options-structure question), [`ticker/nq-2026-07.md`](ticker/nq-2026-07.md) (worked example of this framework, live).
