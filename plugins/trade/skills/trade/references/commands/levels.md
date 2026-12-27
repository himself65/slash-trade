---
type: Command Reference
title: "/trade levels [roots]"
description: Draw the current ICT level map for futures (default ES, NQ, GC, CL) — liquidity pools with their raid status, session highs and lows, opens, unfilled fair value gaps, the dealing range — as a table, a chart page and a TradingView Pine script, computed by a bundled script from Unusual Whales futures candles.
tags: [command, levels, ict, futures, es, nq, gc, cl, liquidity, fvg, pine-script]
generated: { by: "project:slash-trade", at: "2026-12-23T18:00:00Z" }
---

# /trade levels [roots]

Draws where the levels are right now. It answers "NQ 的点位 / 画一下 ICT 点位 / where are the stops / key levels for ES and gold". It does not answer which way price goes: the map is location and timing only, per [`../ict-framework.md`](../ict-framework.md) §4.

## Arguments

- **No argument** → `ES NQ GC CL`.
- **One or more futures roots** → those instead. Any CME-group root that Unusual Whales lists works (`RTY`, `YM`, `SI`, `HG`, `NG`, `ZN` …). Micros map to their parent (`MNQ` → `NQ`, `MES` → `ES`, `MGC` → `GC`, `MCL` → `CL`).
- A stock or ETF ticker is out of scope for the script. Build that map by hand from the OHLC endpoint, with the definitions in `ict-framework.md` §2 and the output block in §6.

## Step 1: run the script

```bash
python3 <skill dir>/scripts/ict_levels.py [ROOT ...] --out <dir>
```

- `<skill dir>` is this skill's base directory (the folder that holds `SKILL.md`).
- `--out` is where the three files go. The map is a snapshot that a rerun rebuilds in seconds, so a scratch directory is correct here. Without `--out` the script uses the system temp directory.
- The script is read-only (GET requests only) and uses the Python standard library. It finds `UNUSUAL_WHALES_API_KEY` in the order [`../unusual-whales.md`](../unusual-whales.md) §1 gives.
- It picks the front contract by three-session volume, so a roll is followed automatically. Within five days of expiry the header says `ROLL WITHIN 5 DAYS`. Pass that warning on.

It prints one markdown section per instrument and writes:

| File | What it is |
|---|---|
| `ict-levels.html` | One chart per instrument: the prior and current trading day on 5-minute closes, session bands, level lines with labels, FVG zones. Light and dark theme. |
| `ict-levels.pine` | One TradingView indicator for all the roots. On any chart it draws the levels of that chart's root, micros included. |
| `ict-levels.json` | The same levels as data. |

## Step 2: answer

1. **Source line first**: `Sources: UW futures candles (<contract>, latest 5m bar opened <time> ET)`. The time is in each section's header, and that bar may still be forming.
2. **Per instrument, the short map.** Do not paste the full tables. Give:
   - last price, session, daily ATR;
   - the nearest three or four levels above and below, each with its status;
   - any zone price is inside or next to;
   - the dealing-range line.

   Offer the full table on request.
3. **Show the chart.** In a host that can send or render a file, send `ict-levels.html`, or a screenshot of it. Elsewhere give the path.
4. **Offer the Pine script** when the user charts on TradingView: open the Pine Editor, paste `ict-levels.pine`, click *Add to chart*. Say two things with it: the levels are a snapshot (rerun this command and paste again to refresh), and the script is generated, so an editor error should be reported back.
5. **Close with the grade line**: location and timing only. Take any direction call from the drivers ([`../overnight-futures-framework.md`](../overnight-futures-framework.md)) or the evidence table, never from the map.

## What each line means

Times are New York. A trading day runs 18:00 → 17:00.

| Label | Definition |
|---|---|
| `PDH` / `PDL` | High and low of the prior full trading day (18:00 → 17:00) |
| `prior NY-session high / low` | High and low of the prior day's 09:30–16:00 |
| `prior-week high / low` | High and low of the prior calendar week |
| `20d` / `40d` / `60d high / low` | Extremes of the last 20 / 40 / 60 completed sessions |
| `Asia` / `London` / `NY AM` / `NY PM high / low` | Today's completed windows: 20:00–00:00, 02:00–05:00, 09:30–11:00, 13:30–16:00. A window still forming is left out. |
| `overnight high / low` | 18:00 → 09:30, shown once New York has opened |
| `today's high / low` | The current trading day so far, status `live` |
| `1h swing high / low` | A one-hour bar higher (lower) than the two bars on each side, not traded through since |
| `equal highs / lows ×n` | Two or more such swing points within 0.04 × daily ATR of each other |
| `18:00` / `midnight` / `08:30` / `09:30 open`, `week open` | Opening prices used as reference levels |
| `1d` / `1h … FVG` | Three-bar gap of at least 0.25 × ATR on that timeframe. The zone is the part not yet traded back into; a sliver under a quarter of the minimum size is dropped. The nearest two per side are kept. |
| `NDOG` / `NWOG` | Gap between the prior close and the 18:00 open, for the day and for the week |
| `Dealing range` | High and low of the last 20 sessions, today included. Above 50% is premium, below is discount. |

**Status** follows rule R2 of the framework:

- `untaken`: price has not traded through the level since it formed.
- `raided, closed back …`: price traded through it and the latest 5-minute close is back inside. This is the only state that may be called a sweep.
- `broken, trading …`: price is through it and holding. This is a break. Do not call it a sweep.

A broken low sits above price and a broken high below it, so the "Above price" table can list lows and the "Below price" table can list highs. Read the status column.

## Optional overlay: dealer gamma for ES and NQ

Add this only when the question asks for it or the read turns on it.

1. Pull `gex-levels` for `SPX` and `NDX` (UW).
2. Convert each index level to futures points: `future = index level × (futures price ÷ index price)`, with **both prices from the same minute and the futures price from the contract on the map**. During RTH use the current pair. Outside RTH use the last cash close and that contract's 5-minute bar that ended at the cash close (16:00 ET, 13:00 on a half day), never the live futures price against a stale index close. State the ratio and its timestamp. If you cannot get a same-minute pair, leave the overlay out and say so.
3. Label the lines as gamma levels with their snapshot time. They are not ICT levels.

Never copy an index or ETF level onto a futures chart unconverted. GC and CL have no comparable overlay here.

## When the data is missing

The script exits with a line that starts `UNAVAILABLE:` when no key resolves, or when the plan does not include futures (HTTP 401, 402 or 403; the endpoint needs the Advanced tier or the futures add-on). An unknown root comes back as `no active <ROOT> contract returned`.

Two of these exits do not mean the data is missing:

- `UNAVAILABLE: no network connection` means the shell has no network access. In a sandboxed host such as Codex, request network access for this command and rerun it once before treating the source as missing.
- `UNAVAILABLE: no UNUSUAL_WHALES_API_KEY` in a session that has a UW MCP server means the script cannot use the MCP's credentials. Tell the user to set `UNUSUAL_WHALES_API_KEY` in the environment or in a `.env` from the lookup order, then rerun.

Do not rebuild the map from guesses. Follow "Source first, and ask when a source is missing" in [`../../SKILL.md`](../../SKILL.md). Say what is missing and why. If the TradingView reader is already connected, run the reduced map below and check the returned rows. If they are valid, give them as a table titled "reduced map: today's range only, no ICT levels", then offer the ETF conversion. If the rows are empty or wrong, say so and give no levels from them. If the reader is not connected, give these choices and wait, because a relaunch closes the user's charts:

- a **reduced map** from the TradingView desktop reader: `screener --market futures --tickers "CME_MINI:NQ1!,CME_MINI:ES1!,COMEX:GC1!,NYMEX:CL1!" --columns "name,open,high,low,close"` for the current session's open, high and low. That gives today's range and the 18:00 open, and nothing else. This route comes from the reader's command reference and has not been run for this command yet, so check the returned rows before using them. The reader needs the desktop app on its debug port, and a relaunch closes the user's charts, so ask first;
- an **ETF conversion** for index futures (QQQ → NQ, SPY → ES): compute the map on the ETF bars and multiply by a same-minute futures ÷ ETF ratio (futures from the reader's `quote`, taken in the same minute as an ETF print). The ETF prints 04:00–20:00 ET, and 20:00–04:00 ET as well when UW returns overnight bars (`session=overnight`, dated to the next trading day). Without a same-minute pair there is no valid ratio, so say that instead of guessing one. Without overnight bars there are no Asia levels and London starts at 04:00. Each converted level carries a few points of error. Say which of these limits apply;
- or no map.

## Limits

- Five-minute history is capped at 5,000 bars, about 18 sessions. Swing points and one-hour FVGs older than that are not seen.
- Daily bars cover the front contract only, about four months. The 60-day lookbacks are the furthest reach.
- Levels come from 5-minute bars. A level can differ by a tick from a chart built on another feed or on a continuous contract.
- The chart draws the prior and current trading day. Levels outside that price range are in the table and the Pine script, not on the chart.

## Related

- [`../ict-framework.md`](../ict-framework.md) — definitions, evidence grades and the usage rules R1–R9
- [`../overnight-futures-framework.md`](../overnight-futures-framework.md) — what is driving the tape, the read that pairs with this map
- [`../gamma-framework.md`](../gamma-framework.md) — the measurable level framework for index products
- [`../pitfalls/30-stop-distance-determines-size.md`](../pitfalls/30-stop-distance-determines-size.md) — turning a level into a stop distance and a size
- [`../unusual-whales.md`](../unusual-whales.md) — futures endpoints and entitlement
