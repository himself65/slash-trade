# AGENTS.md

This file provides guidance to coding agents (Claude Code, OpenAI Codex, and any other tool that reads `AGENTS.md`) when working with code in this repository. `CLAUDE.md` is a one-line `@AGENTS.md` import so Claude Code loads the same file — edit this one, never that stub.

## Project overview

Personal options trading plugin marketplace for Claude Code and OpenAI Codex. Contains one plugin (`trade`) with a **single skill (`trade`) that exposes seven subcommands** via the impeccable-style routing pattern:

- `/trade setup` — asks the user where to scaffold a personal knowledge directory (default `./knowledge/`) and creates the substack / twitter / writedowns layout with templates, then asks for the user's own news source (`/trade setup news` runs that step alone)
- `/trade import <file_path>` — parses one raw artifact (PDF, screenshot, text) into structured YAML inside the knowledge directory
- `/trade report [tickers | basket]` — today's capital-flow / 资金流向 read across one or more names (散户 / 大单 / 机构 from options premium-flow + dark pool)
- `/trade daily <ticker>` — the repeatable one-name daily 看盘 read: tape → activity gate → 大单 block filter ladder → dark-pool baseline → IV term/percentile → dealer GEX + max pain → sector → a **named composite state** + falsification signposts. Routes here for "今天有没有大单 / 成交量怎么样 / IV 拉升了吗 / max pain 在哪 / 现在呢"
- `/trade levels [roots]` — draws the current ICT level map for futures (default `ES NQ GC CL`): liquidity pools with raid status, session highs / lows, opens, unfilled FVGs, dealing range. A bundled script (`scripts/ict_levels.py`) computes it from Unusual Whales futures candles and writes a chart page and a TradingView Pine script. Routes here for "NQ 点位 / 画一下 ICT 点位 / key levels"
- `/trade plans [ticker | watch | drop <ticker>]` — checks the saved "wait for X" plans (`<knowledge>/plans/<TICKER>.md`, written by the `analysis` flow) against completed daily closes with `scripts/plans.py`. Routes here for "哪些触发了 / 我在等什么"
- `/trade analysis [ticker | situation]` — default trade analysis flow. Triggered explicitly, or whenever the first argument doesn't match `setup` / `import` / `report` / `daily` / `levels` / `plans` (so natural-language invocations like "analyze NVDA" route here)

## Repository structure

```
AGENTS.md                       # Agent instructions (this file); CLAUDE.md is an `@AGENTS.md` stub
.claude-plugin/
  marketplace.json              # Claude Code marketplace listing — registers the trade plugin
.agents/
  plugins/
    marketplace.json            # Codex marketplace listing — registers the same plugin
plugins/
  trade/
    plugin.json                 # Plugin manifest (Claude Code; version source of truth)
    .codex-plugin/
      plugin.json               # Codex plugin manifest — same plugin, Codex `interface` metadata
    skills/
      trade/
        SKILL.md                # Single skill — frontmatter, always-on context, Commands table, Routing rules
        README.md
        scripts/
          ict_levels.py         # /trade levels — level computation, chart page and Pine script (stdlib only, read-only)
          plans.py              # /trade plans — tests saved triggers against daily closes (stdlib only; --write edits plan files)
          news_tape.py          # One-day price chart with the user's own headlines on it (spx-0dte-framework.md §5)
        references/
          index.md              # OKF bundle root (README.md is a one-line stub)
          OKF.md                # Open Knowledge Format conformance & schema
          log.md                # Chronological change history (OKF reserved)
          strategies.md         # Always-relevant framework
          stock-evidence-framework.md  # Five-pillar single-stock read (tape, news, fundamentals, retail, macro); loaded by analysis
          gamma-framework.md
          spx-0dte-framework.md   # SPX 0DTE / 末日期权: tested claims, entry gate, exit clock, review order
          price-action-framework.md
          ict-framework.md        # ICT / SMC vocabulary, evidence grades, level-placement rules
          macro-framework.md    # Macro judgment pipeline + dashboard families + output modes
          unusual-whales.md     # Data Access tier 0 — direct UW access when subscribed (gate, endpoints, traps)
          data-access.md        # Data Access tiers 1-3 — TradingView MCP / reader and public sources, tool by tool
          data-collection.md    # Where collected data goes (corpus layout, MANIFEST, privacy)
          overnight-futures-framework.md
          parent-order-flow-framework.md
          strategy-card.md      # Interactive strategy card: when to render, JSON data contract, host fallbacks
          strategy-card.html    # The card page — fill only its JSON block
          pitfalls/             # 42 trading pitfalls + index.md (one file per rule)
          ticker/               # Case studies, worked examples from public data (INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE) + index.md
          commands/             # Subcommand reference files (impeccable pattern)
            setup.md            # /trade setup workflow
            import.md           # /trade import workflow
            report.md           # /trade report workflow (multi-name capital-flow read)
            daily.md            # /trade daily workflow (one-name daily state read)
            levels.md           # /trade levels workflow (ICT level map for futures)
            plans.md            # /trade plans workflow (save, check and watch triggers)
            analysis.md         # default analysis preflight + situation→reference map
            templates/          # Files copied into the user's knowledge dir by /trade setup
              knowledge-index.md
              knowledge-README.md
              substack-template.yaml
              twitter-template.yaml
              writedown-template.md
              plan-template.md  # Copied by `analysis` when it saves a plan, not by setup
    evals/                      # `claude plugin eval` suite: routing, pushback, gates (not in the release zip)
docs/                           # Images and example files the root README shows (not in the release zip)
```

## How the skill works

The pattern is modeled on [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable):

1. **SKILL.md is the single entry point.** It carries the trigger description, the always-on context (Hard Rules, Response Rules, Core Principles, the structure-selection rule, Data Access), a Commands table, and Routing rules.
2. **Subcommand-specific instructions live in `references/commands/<name>.md`** and are lazy-loaded only when the user invokes that subcommand.
3. **Reference content (pitfalls, case studies, frameworks) is lazy-loaded** too — `analysis.md` carries the situation → reference map so the model only reads the specific pitfall / case study files the current question needs.

The `references/` tree is an **Open Knowledge Format (OKF) v0.3** bundle: every pitfall, case study, and framework is a typed markdown concept with YAML frontmatter (`type`, `title`, `description`, `tags`, `generated`), cross-linked into a graph and navigated via `index.md` (each directory keeps a one-line `README.md` stub for GitHub rendering). See `references/OKF.md` for the type vocabulary and schema; record notable additions in `references/log.md`.

### Routing rules (from SKILL.md)

1. No argument → render the Commands table as a menu.
2. First word matches `setup`, `import`, `report`, `daily`, `levels`, `plans`, or `analysis` → load the matching `references/commands/<name>.md` and follow it.
3. First word doesn't match → default to `analysis`; load `references/commands/analysis.md` and treat the full input as the analysis target.
4. Four narrowing exceptions override rule 3: a **single-name "what is it doing today"** question routes to `daily`; a **multi-name money-flow sweep** routes to `report`; a request to **draw or list futures price levels** routes to `levels`; a question about **the saved plans as a set** routes to `plans`.

### SKILL.md frontmatter

`skill-lint` allows only these fields: `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility` — any other key (e.g. `version`, `user-invocable`, `argument-hint`) fails the lint. So keep the frontmatter to:

- `name` — must match the skill directory name; lowercase letters / digits / hyphens, ≤ 64 chars.
- `description` — the trigger definition (comprehensive list of phrases, not a summary). **Hard cap: 1024 characters** — `skill-lint` fails the build past it, so keep it tight.
- `license` — `AGPL-3.0-only`, the same value as in both plugin manifests; it travels with skill-only installs, which do not include the root `LICENSE`.
- `metadata` — a string→string map (skill-lint requirement); used here to declare OKF conformance (`okf_version: "0.3"`, `okf_conformance: references/OKF.md`).

Version lives in `plugins/trade/plugin.json`, not in SKILL.md frontmatter.

## Adding to the knowledge base

> **Destination rule — decide first: *whose* knowledge is it?** First-party, reusable trading knowledge for *every* installer (a pitfall, a framework, a case study written as a worked example from public data) → the curated **`references/`** library (this repo, public). **Anything the user collected or shared from outside** (a substack/X post, a **macro/brokerage research report**, a KOL thread, **any third-party article or link they ask you to read / digest / save to the knowledge base**) → the **user's personal knowledge dir**, never `references/` — even when they say "our knowledge base." When unsure, ask.

### Curated, shared library (lives in this repo, ships to all installers)

**Limit for contributors:** use public sources only, and leave out anyone's own fills, P/L and account size.

- **New pitfall**: copy `plugins/trade/skills/trade/references/pitfalls/_template.md` → `pitfalls/NN-slug.md` (fill the OKF frontmatter — `type`, `title`, `description`, `tags`, `generated` — per `references/OKF.md`), then add a row to `pitfalls/index.md` and a dated entry to `references/log.md`. Also add the pitfall to the relevant situation row in `references/commands/analysis.md`.
- **New case study**: copy `plugins/trade/skills/trade/references/ticker/_template.md` → `ticker/<ticker>-YYYY-MM.md` (fill the OKF frontmatter), then add a row to `ticker/index.md` and a dated entry to `references/log.md`. Cross-link from `references/commands/analysis.md` if it pattern-matches a common situation.
- **Strategy update**: edit `references/strategies.md` directly — flat by design.
- **New subcommand**: add a row to the Commands table in `SKILL.md`, update the Routing rules if needed, and create `references/commands/<name>.md`.
- **Skill description tweak**: edit the YAML `description` field in `SKILL.md` frontmatter (controls what triggers the skill).

### User-private knowledge (lives in a user-chosen directory, default `./knowledge/`, never committed back to this repo)

- Set up by running `/trade setup` — asks for the target path, then scaffolds `<knowledge>/{substack,twitter,writedowns,plans,corpora}/` with templates plus an `index.md` (OKF index, with a `README.md` stub). The user dir is itself an OKF bundle.
- `/trade import <file_path>` parses a source artifact (PDF / screenshot / text) into structured YAML in `substack/` or `twitter/` and keeps a copy of the source in a corpus (L3 — `corpora/` or `$TRADE_CORPUS_DIR`). There are no `raw/` folders inside the knowledge dir; setup offers to move any it finds to a corpus.
- `writedowns/` holds user-authored markdown notes (no parsing needed) **and digests of shared external research** — when the user hands over a macro/brokerage report, article, or link to study or save to the knowledge base, `/trade import <file_path | url>` reads & synthesizes it into a `writedowns/YYYY-MM-DD-<topic>.md` digest (source attribution + not-verified caveat + bear case), in the user's language. See `references/commands/import.md`.
- The `analysis` flow auto-loads matching `.yaml` / `.md` files when relevant to the current trade question (it skips `corpora/`, which is queried on demand, and any `*/raw/` folder).
- Templates copied into the user's knowledge dir live under `plugins/trade/skills/trade/references/commands/templates/`.

## Plugin system

One plugin directory serves both hosts; each reads its own manifest and both discover the same `skills/trade/SKILL.md`.

- `.claude-plugin/marketplace.json` — Claude Code marketplace listing.
- `plugins/trade/plugin.json` — Claude Code plugin manifest. The skill under `plugins/trade/skills/trade/` is auto-discovered via its `SKILL.md` frontmatter.
- `.agents/plugins/marketplace.json` — Codex marketplace listing (`source: local`, `path: ./plugins/trade`, relative to the repo root). `codex plugin marketplace add himself65/slash-trade` reads it off the default branch.
- `plugins/trade/.codex-plugin/plugin.json` — Codex plugin manifest: `skills: ./skills/` plus the `interface` block the Codex plugin browser renders. Keep only `plugin.json` inside `.codex-plugin/`.

**Version bumps must touch all three manifests.** `plugins/trade/plugin.json` is the source of truth. `.claude-plugin/marketplace.json` mirrors it in **two** places — `metadata.version` and `plugins[0].version` — and `plugins/trade/.codex-plugin/plugin.json` mirrors it in `version` (Codex caches installs per version, so a stale one never refreshes). They drift silently otherwise: the release workflow only packages the skill directories, so a stale manifest never appears in a release artifact, but it *is* what `npx plugins add himself65/slash-trade` and `codex plugin marketplace add himself65/slash-trade` read off the default branch. CI enforces both: `himself65/skill-lint@v3` (3.1.0+) auto-detects `.claude-plugin/marketplace.json` and fails on drift, and the `codex-manifest` job in `skill-lint.yml` fails when the Codex manifest's version differs from `plugins/trade/plugin.json`. `pnpm bump` passes the Codex manifest to `ccbump --files`, so it bumps all three.

**Release is automatic — bumping the version in `plugin.json` *is* the release.** On every push to `main`, `.github/workflows/auto-tag.yml` reads `plugins/trade/plugin.json`; if no `vX.Y.Z` tag matches that version yet, it creates and pushes the tag, then calls `.github/workflows/release-skills.yml` to zip each skill and publish the GitHub release. It is idempotent — a push whose version is already tagged does nothing — and `workflow_dispatch` can backfill a release that was missed. Pushing a `vX.Y.Z` tag by hand still works and takes the same path.

The two workflows are wired via `workflow_call` rather than letting the tag push trigger the release, because **a tag pushed with `GITHUB_TOKEN` does not fire `on: push: tags`** — GitHub suppresses recursive workflow runs. Don't "simplify" that indirection away; the release would silently stop firing.

Users install via:

```bash
# Claude Code
npx plugins add himself65/slash-trade

# OpenAI Codex
codex plugin marketplace add himself65/slash-trade
codex plugin add trade@trade
```

When invoked as a plugin, the skill is namespaced. Since plugin and skill share the name `trade`, the Claude Code invocation form is `/trade <subcommand>` (or `/trade:trade <subcommand>` if disambiguation is needed). Codex lists it as `trade:trade`; mention it with `$`. Codex CLI 0.176+ matches a plain-language request on the skill name only by default, because it no longer shows the model the descriptions (see the README for the two ways to change that).

**Host-neutral skill text.** The skill runs under both hosts, so instructions in `SKILL.md` and `references/` must not depend on one host's tools or files alone. Name the Claude Code tool and its fallback (for example "`AskUserQuestion`, or a plain question where that tool is missing, as in Codex"), and when the skill reads user config, check `AGENTS.md` beside `CLAUDE.md` (`~/.codex/AGENTS.md` beside `~/.claude/CLAUDE.md`).

## Evals

`plugins/trade/evals/` is a small behavioral suite for `claude plugin eval`. It covers routing, pushback handling and the structure gates, so a prompt edit to `SKILL.md` or `references/` can be measured against the previous version. The skill README (Evals section) explains how to run it and compare two versions, and `plugins/trade/evals/README.md` holds the authoring notes. The suite is outside the release zip, so editing it never needs a version bump. When a prompt change alters a behavior a case pins, such as the pushback rule, the lookup-vs-daily split, or a gate, update the case in the same PR.

## Important constraints

- **No live trade execution.** Analysis is read-only. Staging draft orders through a broker MCP is permitted when its tool only creates an instruction the user must review and transmit at the broker (for example `create_order_instruction` in the IBKR MCP); never transmit a live order or claim one was filled. Equity/ETF only — multi-leg options cannot be staged and stay manual. Never generate code that places trades.
- **Market data priority — tier 0 + three tiers:** (0) **Unusual Whales, only when the user has a subscription** (`UNUSUAL_WHALES_API_KEY` resolves, or a UW MCP server is in the session) — first stop for options flow, dark pool, dealer GEX, IV rank, intraday net-premium ticks and multi-leg packages. See `plugins/trade/skills/trade/references/unusual-whales.md` for the availability gate, the required `UW-CLIENT-API-ID: 100001` header, the endpoint whitelist, and the entitlement gaps (VIX term structure and congress are **not** on this plan; futures candles need the Advanced tier or the futures add-on). No key → the tier does not exist; fall back and say which proxy the read used. Then: (1) TradingView MCP (`finance-data-providers:tradingview-mcp` skill; the headless server upstream renamed to [tradingmcp](https://github.com/atilaahmettaner/tradingmcp) at 1.0.0, now Yahoo-sourced) FIRST for single quotes, the market snapshot, extended hours, a quick options chain and unusual options activity. **It no longer serves futures / 夜盘, TA readouts or screeners**: 1.0.0 removed those tools, and the old PyPI package `tradingview-mcp-server` is archived with no files, so never write that install command. A pre-1.0 pinned build may still list the removed tools; the skill routes by the session's tool list. (2) TradingView desktop reader (`finance-data-providers:tradingview-reader` skill) for **live futures / 夜盘 quotes**, TA columns and screens, options chains **with greeks**, per-strike IV skew, watchlists, alerts, chart screenshots. It needs the desktop app on its debug port, and a relaunch closes the user's charts, so the skill asks first; with no live futures source the skill asks the user instead of substituting. (3) Primary public sources — SEC EDGAR for filings, company IR for transcripts and guidance, FRED for macro series. Without UW, options flow falls back to the TradingView MCP unusual-activity scan and the reply says so. Do not substitute yfinance, web search, or guesses.
