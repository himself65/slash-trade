---
type: Data Source
title: Market data access — TradingView MCP, TradingView reader, primary sources
description: Tool-level detail for Data Access tiers 1 to 3 — what each source serves, which session it covers, how to start it, and the traps. Read before the first TradingView call or when one fails.
tags: [data-source, tradingview, yahoo, futures, edgar, fred]
generated: { by: "project:slash-trade", at: "2026-12-23T18:00:00Z" }
---

# Market data access: tiers 1 to 3

The tier order, the source line and the missing-source rule are in [`../SKILL.md`](../SKILL.md) → Data Access. Unusual Whales (tier 0) has its own file, [`unusual-whales.md`](unusual-whales.md). This file holds what you need to make the other calls.

**Route by the tools the session lists.** A missing tool or an error is a missing source. Do not retry it.

## Tier 1: TradingView MCP

Headless: no desktop app, no login, nothing on the user's screen changes. It reads Yahoo Finance and CoinGecko, so write `Yahoo via MCP` in the source line.

| Tool | Use |
|---|---|
| `yahoo_price` | One quote per call, Yahoo symbols (`BE`, `^VIX`, `EURUSD=X`). RTH close only for stocks |
| `market_snapshot` | Global overview |
| `stock_extended_hours` | Pre-market and after-hours, 04:00–20:00 ET. Compute a pre-market move against `regular.price`; `previous_close` can be one session stale |
| `stock_options_chain` | Chain shape, OI and volume, no greeks. Its IV is not valid for IV rank or skew |
| `stock_options_unusual_activity` | Unusual activity, unsigned: no buyer or seller side |
| `financial_news`, `market_sentiment` | Only with `MARKETAUX_API_TOKEN` set; without it they error |

- **It has no TA readouts, screeners, movers or futures.** Take those from tier 2. Futures candles come from UW when the plan includes them.
- `yahoo_price` on a Yahoo futures symbol (`NQ=F`) is untested and is not a live futures source. If you try it, check the quote timestamp first.
- **To add the server, ask first**, because it changes the user's global config:

```bash
# Claude Code
claude mcp add --scope user tradingview -- uvx --from git+https://github.com/atilaahmettaner/tradingmcp tradingmcp
# Codex
codex mcp add tradingview -- uvx --from git+https://github.com/atilaahmettaner/tradingmcp tradingmcp
```

## Tier 2: TradingView desktop reader

- **Live futures / 夜盘:** `quote` on `NQ1!` / `ES1!` with exchange `CME_MINI`. Futures screens: `screener --market futures`.
- **Also:** TA columns, screens and movers, the options chain with greeks (delta / gamma / theta / vega), per-strike IV skew, expiries with contract counts, watchlists, alerts, TV news and chart screenshots.
- Stock quotes are the RTH close only. NYSE names need `--exchange NYSE`.
- **It needs the macOS desktop app running with its debug port.** Restarting the app to get the port closes the user's charts, so ask first. If `opencli tradingview launch` then leaves the app down, `open -a TradingView --args --remote-debugging-port=9222` brings it back.
- **Reader down and a live futures quote needed:** mark the price as missing, finish the rest of the read, and at the end offer the relaunch or a named outside source such as the user's broker.

## Tier 3: primary public sources

- **SEC EDGAR**: 10-K, 10-Q, S-1, 8-K, Form 4, 13F. **Company IR**: transcripts, decks, guidance. **FRED**: rates, breakevens, liquidity series.
- With UW, financial statements, earnings history, analyst ratings and prediction-market odds are also available there.
- Without UW, options flow falls back to the tier 1 unusual-activity scan. Say that the read is built on that proxy, and drop any line only UW can serve (dark pool, dealer GEX, net-premium ticks).

## Older installs

- A server build from before 1.0.0 also lists futures, scanner and TA tools (`stock_prices`, `coin_analysis`, `futures_category_snapshot`). Use one only when the session lists it and it returns data, and name the build in the source line.
- A config that runs `uvx --from tradingview-mcp-server tradingview-mcp` fails at start, because PyPI archived that project with no files. Replace it with the command above.
