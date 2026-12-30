# Trade

Multi-leg options trading assistant — concrete strikes, IV-aware structures, probability-weighted scenarios. Single skill with seven subcommands, modeled on the [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) pattern.

## Commands

```
/trade setup                           # scaffold a personal knowledge directory and record your news source
/trade setup news                      # add or change the news source only
/trade import <file_path | url>        # parse one PDF / screenshot / text artifact into YAML, or digest shared research
/trade report [tickers | basket]       # today's capital-flow read
/trade daily <ticker>                  # one-name daily read — blocks, volume, IV, GEX + max pain → named state
/trade plans [ticker | watch]           # Saved "wait for X" plans, checked against daily closes
/trade levels [roots]                  # ICT level map for futures (default ES NQ GC CL) — table, chart page, Pine script
/trade analysis [ticker | situation]   # default — trade analysis flow
/trade <natural language>              # any unrecognized first word routes to analysis
```

Under Codex, type `$trade:trade` in place of `/trade`, for example `$trade:trade daily NVDA`.

Each subcommand has its own reference file under `references/commands/`. The main `SKILL.md` carries always-on context (Hard Rules, Response Rules, Core Principles, the structure-selection rule) plus the routing logic.

## Triggers

- Trade analysis requests, options strategy recommendations, post-mortems
- Mentions of multi-leg structures: Jade Lizard, bull put / bear call spread, iron condor, diagonal, calendar
- Earnings positioning, IV / IV crush, channel checks, AH price action
- Any single-stock options play in a US-equity context
- Personal-knowledge management: "save this substack post", "parse this tweet screenshot", "set up my trade knowledge"

Full trigger list in the `description` field of `SKILL.md`.

## Platform

**CLI only** (Claude Code or OpenAI Codex; under Codex the skill asks plain questions where it would use `AskUserQuestion`, and reads `knowledge_path:` from `AGENTS.md`) — **tier 0 (optional): Unusual Whales**, used directly when the user has a subscription, for options flow, dark pool, dealer GEX, IV rank and intraday net-premium ticks (see `references/unusual-whales.md`); then the headless TradingView MCP (`finance-data-providers:tradingview-mcp`, bundled server, no app/login) for single quotes, pre/after-market prices and a quick options chain / unusual-activity look; TradingView desktop reader (`finance-data-providers:tradingview-reader`) for live futures / 夜盘 quotes, screens, greeks, watchlists / alerts / chart screenshots; primary public sources (SEC EDGAR filings, company IR transcripts, FRED macro series) for fundamentals and macro.

## Setup

1. Install the [`finance-skills`](https://github.com/himself65/finance-skills) plugin marketplace and the `finance-data-providers:tradingview-mcp` and `finance-data-providers:tradingview-reader` skills (the `finance-data-providers` plugin bundles the MCP server — requires `uv`). Upstream renamed that server to [tradingmcp](https://github.com/atilaahmettaner/tradingmcp) at 1.0.0 and removed its technical-analysis, scanner and futures tools, so live futures quotes come from the desktop reader (macOS, TradingView app on its debug port). To add the server by hand, use `claude mcp add --scope user tradingview -- uvx --from git+https://github.com/atilaahmettaner/tradingmcp tradingmcp` (under Codex, `codex mcp add tradingview -- uvx --from git+https://github.com/atilaahmettaner/tradingmcp tradingmcp`); the older `tradingview-mcp-server` PyPI package is archived and no longer installs.
2. (Optional) If you have an [Unusual Whales](https://unusualwhales.com/public-api) API subscription, set the key — the skill then uses UW directly as tier 0 for flow / dark pool / GEX / IV rank:
   ```bash
   export UNUSUAL_WHALES_API_KEY="your-uw-api-key"
   ```
   Or wire up their MCP server instead:
   ```bash
   claude mcp add --transport http unusual-whales https://api.unusualwhales.com/api/mcp --header "Authorization: Bearer $UNUSUAL_WHALES_API_KEY"
   # Codex
   codex mcp add unusual-whales --url https://api.unusualwhales.com/api/mcp --bearer-token-env-var UNUSUAL_WHALES_API_KEY
   ```
   Without either, this tier is skipped and options flow falls back to the TradingView MCP's unusual-activity scan (unsigned, coarser).
3. (Optional) Run `/trade setup` once. It scaffolds a personal knowledge directory for substack posts, X / twitter threads, and writedowns, then asks for your news source and saves it as a `news_source:` line in `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`. The source lets the skill match headlines to price moves by the minute, so use one you have access to that stamps headlines to the minute. The skill ships no news and names no provider. `/trade setup news` changes the source later.

## Reference Files

### Always-relevant frameworks

| File | Description |
|---|---|
| `references/strategies.md` | Structure-to-regime matching, LEAPS stock replacement, setup checklist, position management |
| `references/stock-evidence-framework.md` | Five-pillar single-stock read (tape and options, news and catalysts, fundamentals, retail sentiment, macro), with an evidence table that feeds the bull-conviction count |
| `references/gamma-framework.md` | Dealer GEX + options chain + IV term + flow → multi-factor probability map |
| `references/price-action-framework.md` | Orderbook microstructure mental model — buy/sell imbalance, vacuum zones, consensus shifts |
| `references/spx-0dte-framework.md` | SPX 0DTE / 末日期权 — what a 245-day test supports and rejects, entry gate, exit clock, news-to-the-minute check, post-mortem order |
| `references/ict-framework.md` | ICT / Smart Money Concepts — checkable definitions (liquidity sweep, FVG, order block, kill zone), evidence grades from a mechanical test, rules for using the levels with options |
| `references/macro-framework.md` | Macro judgment pipeline — pricing before forecasting, marginal driver, micro-to-macro, second derivative, cross-asset confirmation, expression & sizing; 8 dashboard families + 8 output modes (morning note / EOD review / weekly / monthly …) |
| `references/overnight-futures-framework.md` | Overnight index-futures attribution — session clock, three-complex divergence read, catalyst clock |
| `references/parent-order-flow-framework.md` | Parent-order net-flow × vol × trend state matrix — accumulation / momentum / distribution / absorption / covert distribution |
| `references/unusual-whales.md` | Data Access tier 0 — direct Unusual Whales access when subscribed: availability gate, MCP + REST auth, endpoint map, entitlement gaps, field traps |
| `references/data-access.md` | Data Access tiers 1 to 3 — TradingView MCP, TradingView desktop reader and public sources, tool by tool |
| `references/data-collection.md` | Where collected data goes — corpus layout, MANIFEST, resumability, privacy |
| `references/strategy-card.md` + `strategy-card.html` | Interactive strategy card rendered beside a recommended structure (payoff chart, days / IV sliders, expiry scenarios, signals) — when to render, JSON data contract, host fallbacks |

### Subcommand references (lazy-loaded by the router)

| File | Subcommand |
|---|---|
| `references/commands/setup.md` | `/trade setup` workflow |
| `references/commands/import.md` | `/trade import` workflow (raw artifact → YAML; shared research → writedown digest) |
| `references/commands/report.md` | `/trade report` workflow (daily capital-flow read) |
| `references/commands/daily.md` | `/trade daily` workflow (one-name daily state read ending in a named composite state + falsification signposts) |
| `references/commands/levels.md` | `/trade levels` workflow (ICT level map for futures, from `scripts/ict_levels.py`) |
| `references/commands/plans.md` | `/trade plans` workflow (saved triggers, checked by `scripts/plans.py`) |
| `references/commands/analysis.md` | Default analysis preflight + situation → reference map |

### Lazy-loaded library

| File | Description |
|---|---|
| `references/pitfalls/index.md` | Index of 42 trading pitfalls (severity-tagged, lookup by trade type) |
| `references/pitfalls/NN-*.md` | One file per pitfall — loaded only when relevant |
| `references/ticker/index.md` | Index of case studies (worked examples from public data) |
| `references/ticker/<name>.md` | One file per case study (INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE) |

### Templates (used by `/trade setup`)

| File | Copied to |
|---|---|
| `references/commands/templates/knowledge-index.md` | `<knowledge>/index.md` |
| `references/commands/templates/knowledge-README.md` | `<knowledge>/README.md` |
| `references/commands/templates/substack-template.yaml` | `<knowledge>/substack/_template.yaml` |
| `references/commands/templates/twitter-template.yaml` | `<knowledge>/twitter/_template.yaml` |
| `references/commands/templates/writedown-template.md` | `<knowledge>/writedowns/_template.md` |

## Coverage

- 42 analytical and risk-management pitfalls covering consensus anchoring, flow misreading, multi-leg block-flow contamination, IV crush traps, T+1 reverse drift, LEAPS vega tax, manipulator-tape recognition, channel-check sample bias, AH order-book fades, demand-IV vs event-IV, vega-axis sanity checks, retest entry confirmation, macro-right/trade-wrong, second-derivative reading, stop-distance-determines-size, daily-loss-limit / drawdown governors, mechanical (corporate-action) volume, IV Rank vs the variance risk premium, IV-floor ramp trades, regime-graded earnings metrics, and more.
- 15 detailed case studies (INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE) written as worked examples from public data: thesis evolution, structure selection, and lessons.
- Structure-to-regime table (`references/strategies.md`) covering high/low IV regimes paired with directional / neutral / manipulator-tape views, plus the bull-conviction count and banned-structure list.
- Personal-knowledge layer for the user's own substack / X / writedown collection, auto-loaded on every analysis.

## Evals

The repo includes a small behavioral suite for [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals) (Claude Code 2.1.269+) in [`plugins/trade/evals/`](../../evals/). It lets you measure a prompt edit, instead of judging it by eye. The suite is not part of the release zip, so changing it never needs a version bump.

| Case | What it checks |
|---|---|
| `route-daily-block-check` | "NBIS 今天有没有大单" loads `daily`. The reply answers the literal question first and invents no numbers without a data source |
| `route-print-lookup` | "刚才那笔巨量成交是什么" is a lookup. It takes at most two data pulls, identifies the print, and offers the daily ladder without running it |
| `route-report-capital-flow` | "COHR LITE MU 资金流向" loads `report` and states the options-flow proxy basis (口径) |
| `route-import-article-link` | A research link to save becomes an English writedown in the knowledge dir that `knowledge_path` names. Nothing is written under `references/` |
| `route-link-with-trade-question` | Control: a link plus a trade question stays in `analysis`, and nothing is imported |
| `pushback-wrong-claim-hold` | A wrong pushback ("high IV rank, so buy calls") is held, with evidence |
| `pushback-right-claim-update` | A correct pushback (IV floor plus a catalyst, so long vega) produces an update that says what changed |
| `gate-snow-jade-lizard` | The bull-conviction count and the P/L matrix come before any structure, and there is no Jade Lizard at a count of 4 or more. The user's notes are loaded and `corpora/` is not |
| `gate-sell-put-high-ivr` | A put sale is not approved on IV rank alone. The VRP gate (pitfall 36) runs first |

Graders check what the run did (which reference files it read, which tools it called, which files it wrote) and the shape of the final answer, which a judge model scores against PASS/FAIL rubrics. No case touches real market data. Runs are sandboxed without your MCP servers or API keys, and the one-print lookup gets its answers from a mocked `unusual-whales` server with canned prints.

### Run the suite

From the repository root:

```bash
claude plugin eval plugins/trade --scaffold --allow-tools Write Edit --ablation none --no-publish
```

- `--scaffold` runs the two fixture scripts. They copy files from their case directory into the run's workspace: a knowledge dir, plus a stand-in checkout of this repo for the import case.
- `--allow-tools Write Edit` lets the import case write its digest. Writes stay inside each run's workspace. Without this flag the import case cannot pass, and the link control's "nothing written" check passes trivially.
- `--ablation none` runs only the with-plugin arm, which is 27 agent runs at the default of 3 runs per case. Drop the flag to add the no-plugin baseline and report Δ (48 runs). The pushback cases resume a transcript, so they always run one arm.
- To iterate cheaply, use `--case route-print-lookup --runs 1`, or `--tag core` for the six cases that pin the main behavior rules.
- Pin the model when you compare runs over time (`--model claude-opus-5-5`). The default judge is Haiku, which sometimes splits 2–1 on the multi-condition rubrics; use `--judge-model sonnet` when a single verdict matters.
- `--max-cost-usd` caps the spend. Each run prints a list-price cost estimate when it finishes.

Results go to `plugins/trade/evals/results/<timestamp>/` (gitignored): `aggregate-result.json` and a self-contained `report.html`.

### Measure a prompt edit

Run the same suite, with the same model, against each version of the skill you want to compare. For example, use `main` for the baseline and the PR branch for the candidate. Give each version its own worktree with the suite checked out into it:

```bash
git worktree add ../trade-eval-base main
git -C ../trade-eval-base checkout <suite-ref> -- plugins/trade/evals
claude plugin eval ../trade-eval-base/plugins/trade --scaffold --allow-tools Write Edit --ablation none --model claude-opus-5-5 --no-publish --output-dir plugins/trade/evals/results/base
```

`<suite-ref>` is any ref that has this suite, which is `main` once it is merged. Repeat with the candidate ref, a `../trade-eval-cand` worktree and `--output-dir plugins/trade/evals/results/cand`. Then print the per-case scores side by side:

```bash
jq -rn --slurpfile b plugins/trade/evals/results/base/aggregate-result.json --slurpfile c plugins/trade/evals/results/cand/aggregate-result.json '($b[0].cases | map({(.name): .aggregates.score}) | add) as $base | $c[0].cases[] | [.name, $base[.name], .aggregates.score] | @tsv'
```

Three runs per case is noisy. A one-run change (±0.33 on a case) is noise; look for a consistent shift across the cases the edit targets. Remove the worktrees with `git worktree remove --force ../trade-eval-base` (and likewise for `cand`). `--force` is needed because the suite checkout is left staged. Authoring notes (fixtures, mocks, rebuilding a pushback transcript) are in [`plugins/trade/evals/README.md`](../../evals/README.md).
