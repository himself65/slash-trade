---
okf_version: "0.3"
title: Trade Knowledge Base
description: Options-trading frameworks, 42 pitfalls, worked case studies and command workflows for the `trade` skill. Use it for US-equity options, futures and macro trade questions.
license: AGPL-3.0-only
---

# Trade Knowledge Base

The curated, shared knowledge bundle behind the `trade` skill. It is an **[Open Knowledge Format (OKF) v0.3](OKF.md)** bundle: a graph of markdown concept files with YAML frontmatter, loaded lazily via the situation → reference map in [`commands/analysis.md`](commands/analysis.md). The single entry point and always-on context is [`../SKILL.md`](../SKILL.md).

## Conformance

- **[`OKF.md`](OKF.md)** — Open Knowledge Format conformance & mapping (type vocabulary, frontmatter schema, bundle conventions).
- **[`log.md`](log.md)** — chronological change history of this knowledge base.

## Always-relevant frameworks

| File | Type | What it covers |
|---|---|---|
| [`strategies.md`](strategies.md) | Framework | Structure-to-regime matching, the three axes (direction / vega / asymmetry), LEAPS stock replacement, setup checklist, position management. |
| [`stock-evidence-framework.md`](stock-evidence-framework.md) | Framework | Five-pillar single-stock read: tape and options, news and catalysts, fundamentals, retail sentiment, and macro. Covers per-pillar sources, freshness rules and traps, horizon weights, and the evidence table that feeds the bull-conviction count. Loaded by `analysis` before a single-stock direction or structure call. |
| [`gamma-framework.md`](gamma-framework.md) | Framework | Dealer GEX + options chain + IV term + flow → multi-factor probability map. Includes a 15-year index test of GEX sign and DIX. |
| [`price-action-framework.md`](price-action-framework.md) | Framework | Orderbook microstructure mental model — why the same news lands differently. |
| [`spx-0dte-framework.md`](spx-0dte-framework.md) | Framework | Same-day SPX options (0DTE / 末日期权): a 245-day test of butterflies, exits, single legs and GEX strikes; the entry gate, structure by view, exit clock, minute-level news check and post-mortem order. |
| [`ict-framework.md`](ict-framework.md) | Framework | ICT / Smart Money Concepts: checkable definitions for liquidity pools, sweeps, FVGs, order blocks, kill zones and the entry models; an evidence grade per claim from a mechanical test against no-memory nulls; the rules for using ICT levels with options (location and timing, never direction); the ICT map output block. |
| [`macro-framework.md`](macro-framework.md) | Framework | Macro judgment pipeline — seven questions, marginal driver → micro-to-macro → market-implied pricing → second derivative → price as evidence → cross-asset confirmation → expression & sizing; eight dashboard families mapped to this stack; eight output modes (morning note / EOD review / weekly / pre-trade consult / monthly / 13F / divergence watch / thematic deep dive). |
| [`overnight-futures-framework.md`](overnight-futures-framework.md) | Framework | Overnight index-futures (夜盘) attribution — session clock, three-complex divergence read, catalyst clock, scenario output, data-freshness caveats. |
| [`parent-order-flow-framework.md`](parent-order-flow-framework.md) | Framework | Parent-order (母单) net-flow × volatility × trend state matrix — accumulation / momentum / distribution / capitulation / absorption, with measurement caveats. |

## Data sources

| File | Type | What it covers |
|---|---|---|
| [`unusual-whales.md`](unusual-whales.md) | Data Source | Direct Unusual Whales access when the user has a subscription (Data Access **tier 0**) — availability gate, MCP + REST auth, endpoint map by trading question, entitlement gaps (volatility add-on, congress, futures), and verified field traps. Load it before writing any UW request; skip the tier entirely when no key resolves. |
| [`data-access.md`](data-access.md) | Data Source | Tool-level detail for Data Access **tiers 1 to 3**: what the TradingView MCP, the TradingView desktop reader and the public sources serve, which session each covers, how to start them, and what older installs still list. Load it before the first TradingView call or when one fails. |
| [`data-collection.md`](data-collection.md) | Convention | Durable corpus rule — collected data never lives in a temp directory. Path resolution (`$TRADE_CORPUS_DIR` → `<knowledge>/corpora/` → ask), the `MANIFEST.md` / `raw/` / `derived/` / `scripts/` layout, mandatory gap accounting that feeds pitfall 33's denominator, resumability rules, and the private-repo requirement for paid or closed-community sources. |

## Output

| File | Type | What it covers |
|---|---|---|
| [`strategy-card.md`](strategy-card.md) | Convention | Interactive strategy card rendered beside a concrete structure recommendation: payoff chart, days and IV sliders, expiry scenario row, signals. Covers when to render it, the JSON data contract for [`strategy-card.html`](strategy-card.html), host fallbacks, and the rule that the card and the text show the same numbers. |

## Pitfalls

**[`pitfalls/index.md`](pitfalls/index.md)** — 42 analytical and risk-management biases (`Trading Pitfall`), one file per rule, with lookup-by-trade-type. Load individual `pitfalls/NN-*.md` files when a matching situation arises.

## Case studies

**[`ticker/index.md`](ticker/index.md)** — worked examples from public market data (`Trade Case Study`): INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE. Load when the current setup pattern-matches one of them.

## Command references

| File | Command | What it does |
|---|---|---|
| [`commands/setup.md`](commands/setup.md) | `/trade setup` | Scaffold the user's personal knowledge OKF bundle and record their news source. |
| [`commands/import.md`](commands/import.md) | `/trade import` | Parse one raw artifact into a structured knowledge file. |
| [`commands/report.md`](commands/report.md) | `/trade report` | Daily capital-flow / 资金流向 read (散户 / 大单 / 机构 proxied from options premium-flow). |
| [`commands/daily.md`](commands/daily.md) | `/trade daily` | One-name daily 看盘 read — tape, activity gate, block (大单) filter ladder, dark-pool baseline, IV term/percentile, dealer GEX + max pain → a named composite state + falsification signposts. |
| [`commands/levels.md`](commands/levels.md) | `/trade levels` | Current ICT level map for futures (default ES, NQ, GC, CL) — pools with raid status, session highs / lows, opens, unfilled FVGs, dealing range — as a table, a chart page and a Pine script, computed by [`../scripts/ict_levels.py`](../scripts/ict_levels.py). |
| [`commands/plans.md`](commands/plans.md) | `/trade plans` | Saved triggers behind a "wait" verdict — save, check against daily closes, watch. |
| [`commands/analysis.md`](commands/analysis.md) | `/trade analysis` | Default analysis flow — preflight + situation → reference map. |

## User-private knowledge bundle

`/trade setup` scaffolds a second OKF bundle in a user-chosen directory (default `./knowledge/`) for substack posts, X threads, and writedowns. It is never committed back here. Its index template is [`commands/templates/knowledge-index.md`](commands/templates/knowledge-index.md).
