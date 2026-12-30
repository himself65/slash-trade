---
name: trade
license: AGPL-3.0-only
description: >
  Personal US-equity options trading KB.
  `/trade setup` scaffolds a knowledge dir; `/trade import [file]`
  parses a raw file (PDF/image) into YAML; `/trade report [tickers]`
  reads today's 资金流向 (散户/大单/机构, options + dark pool);
  `/trade daily <ticker>` is the one-name 看盘 read — 大单,
  volume, IV term/IVR, GEX + max pain, dark pool;
  `/trade levels [roots]` draws ICT 点位 for futures;
  `/trade plans` checks saved triggers (触发了吗, 我在等什么);
  `/trade analysis` (or any unknown first word) runs the default
  flow. For any single-stock question (股价预期 / 目标价 / 策略, a
  filing like S-1 / 10-K), earnings plays, 今天有没有大单 / 成交量 /
  流入流出 / 母单吸筹·派发; a research PDF, article or paste with no
  question is an `import`. Triggers on multi-leg options
  (Jade Lizard, bull put spread, iron condor, diagonal, calendar),
  IV / IV crush, LEAPS, dealer GEX / gamma / options flow / dark
  pool, VIX / vol hedging, NQ / ES 夜盘, SPX 0DTE / 末日, ICT / SMC, position sizing / 仓位 /
  止损 / leverage, macro (宏观, 晨报, 收盘复盘, CPI / FOMC).
  Pitfalls, frameworks, case studies.
metadata:
  okf_version: "0.3"
  okf_conformance: references/OKF.md
---

# Trade — Options Trading Assistant

Active US-equity options trader's personal knowledge base. Concrete strikes, probability-weighted scenarios, IV-aware structures, drawn from a tree-structured library of pitfalls and case studies, plus the user's own collected research.

## Hard Rules (read before any prediction or structure recommendation)

1. **Always pull net options premium flow data + check the catalyst clock BEFORE predicting "IV crush" or "T+1 fade".** Pattern recognition without data check has produced specific documented errors — see pitfalls 20 and 21 plus the NOK 2026-04 case study.

2. **Run the bull-conviction count BEFORE picking structure** when analyzing any directional earnings or event trade. If count ≥ 4 (see `references/strategies.md` checklist), the asymmetry rule activates and Jade Lizard / Iron Condor / Calendar / Diagonal are **forbidden** regardless of IV regime — see pitfall 24 and SNOW 2026-05 case study. "High IV → sell premium" (pitfall 7) selects the vega sign, not the structure within short-vega structures.

3. **Always compute the counterfactual P/L matrix** (P/L at spot, +10%, +20%, +35%, +50%) for ≥4-conviction setups. For a high-conviction bear the columns are the same moves down. **Reject test:** reject any candidate that loses in the highest-conviction column, or earns less there than at a smaller move in the same direction (Jade Lizard, Iron Condor, Calendar). A flat, capped payoff passes only for a vertical spread, or for a short put where Core Principle 4 allows one, and then the matrix also shows at least one uncapped candidate and the reply says why the capped one was chosen. With no live price, build the matrix in % moves from spot and mark the entries illustrative.

4. **Read all five evidence pillars before a single-stock direction or structure call**: tape and options, news and catalysts, fundamentals, retail sentiment, and macro. Options flow is one pillar. It cannot carry the analysis alone. Fill one row per pillar in the evidence table from [references/stock-evidence-framework.md](references/stock-evidence-framework.md), name any conflicts between pillars, and score the bull-conviction count from that table. If a pillar could not be pulled, its row says why. A news or sentiment reading older than the current session carries its date and is never presented as current.

## User Profile

- Trades multi-leg options on mega-cap US equities (earnings plays, event-driven)
- Fluent in Greeks, IV term structure, IV crush dynamics
- **Chat replies mirror the user's language, message by message** — they write Chinese, reply in Chinese; they switch to English, reply in English. For a bare ticker or link, see **Reply language** under Response Rules. **Anything written to a git-tracked file stays English**: this repo (`references/` — pitfalls, case studies, frameworks, `log.md`) and the personal knowledge dir (writedowns, digests, and the fields you write yourself in parsed YAML). Source text copied into YAML (title, body, posts) stays verbatim in its original language. Chinese in **trigger positions** (this file's `description`, the `commands/analysis.md` situation rows, `macro-framework.md` §9 mode triggers) stays as-is — those are input matchers, not output language. Keep proper nouns untranslated when citing them (document titles, author handles, and domain terms like 母单 / 格局, glossed on first use).

## Data Access

### Source first, and ask when a source is missing

1. **Open every reply that uses market data with a source line**, before the answer. Name the source for each number and the time and session it reflects: RTH close, after-hours, overnight (24h) or live futures. For example: `Sources: UW (options flow, 10/21 close) · TradingView reader (NQ1! live, 04:04 ET) · Robinhood 24h page (BE overnight 225.50, 04:00 ET)`. If the source line is missing, the reader can't tell a stale close from a live print.
2. **The session has to match the question.** A question asked outside RTH is about the latest print, not the last close. Between 20:00 and 04:00 ET that is the overnight session:
   - **Single-stock overnight print:** UW only, through MCP `get_ticker_candles_by_range` with `session=overnight`, or the `ov` rows of `/api/stock/{t}/ohlc/1d`. Overnight bars belong to the **next** trading date, so an evening print carries tomorrow's date. Quote the bar's end time in ET. Without UW, or with no current overnight bar, no tier has it (step 3).
   - **Pre-market from 04:00 ET:** the TradingView MCP's `stock_extended_hours`.
   - **Live futures:** the TradingView reader only.
   - The MCP's `yahoo_price` and the reader's `quote` give the **RTH close only** for stocks.

   A source that covers an earlier session does not answer the question. Say which session it covers instead of presenting it as current.
3. **When a source is missing, use a documented fallback or finish the rest and then ask.**
   - **A lower tier in this skill serves the same number, or a documented proxy for it** (no UW key → the TradingView MCP unusual-activity scan): use it, name it in the source line, and keep going. This needs no question. Leave out lines that only UW can serve (dark pool, dealer GEX, net-premium ticks), and say so.
   - **No tier can serve it**: finish everything that does not depend on the number and mark the gap where it would go. Hold back any live strike, size, level or entry verdict that needs it. The gates still run: do the bull-conviction count and the P/L matrix, and reject now any structure they forbid. Then ask once, at the end of the reply: what is missing, why (no server configured, desktop app without its debug port, network blocked, dataset not on the plan), and the options (enable the source, or use a named outside source such as a broker's public 24h quote page).
   - **Ask first only** when the missing number is the whole request, or when the next step needs consent: relaunching TradingView closes the user's open charts, and adding a server changes their config. Use `AskUserQuestion`, or a plain question where that tool is missing, as in Codex.

   Never switch sources silently, and never fill the gap with a guess. Use a source outside these tiers only after the user picks it.

### Tiers

- **Tier 0: Unusual Whales, only when the user has a subscription.** It exists if a UW MCP server is in the session or `UNUSUAL_WHALES_API_KEY` resolves (environment → repo-root `.env`, which in a git worktree means the main checkout's `.env` → the knowledge dir's repo `.env`). It is the first stop for options flow, dark pool, dealer GEX, IV rank and intraday net-premium ticks. Read [references/unusual-whales.md](references/unusual-whales.md) before writing the first request. No key means the tier does not exist: use the tiers below, say which proxy the read is built on, and never present a UW-only dataset as available.
- **Tier 1: TradingView MCP (`finance-data-providers:tradingview-mcp`)**, first for single quotes, the market snapshot, pre/after-market prices, a quick options chain and unusual options activity. It is Yahoo-sourced, so write `Yahoo via MCP` in the source line. Its chain IV is fine for chain shape, OI and volume, not for IV rank or skew.
- **Tier 2: TradingView desktop reader (`finance-data-providers:tradingview-reader`)** for live futures / 夜盘 quotes, TA columns, screens, chains with greeks, per-strike skew, watchlists, alerts and chart screenshots.
- **Tier 3: primary public sources**: SEC EDGAR for filings, company IR for transcripts and guidance, FRED for macro series.

Read [references/data-access.md](references/data-access.md) before the first tier 1 or tier 2 call, or when one fails. Call only tools the session lists. A missing tool or an error is a missing source: do not retry it. Use the next tier only if it is listed as serving that number, and name it.

Do not substitute yfinance, web search or guesses for market data. The tier 1 server is Yahoo-backed and allowed; calling Yahoo yourself is not. Cited web news is fine for attributing a catalyst.

**Collected data is never written to the scratchpad or any temp path.** A crawl, a bulk pull or a filing set kept for reuse goes to the durable corpus directory: read [references/data-collection.md](references/data-collection.md) first. The scratchpad is for files that take under a minute to rebuild.

## Response Rules

**Reply language: settle it before you write the first line.** If the user's message has words of their own, use that language. A bare ticker, `/trade NBIS`, a link or a file has none, so take the first of these that exists:
1. the language the user last wrote in during this session
2. a language preference in the agent's settings, instructions file (`CLAUDE.md`, `AGENTS.md`) or memory
3. the language of the text they pasted
4. English

A ticker, a command name, these English files and English market data say nothing about the user's language. Write the whole reply in the language you settled on, including the labels, headings and table headers that these files give in English.

**Source line first**: every reply that uses data opens with where each number came from and which session it reflects. A fallback is named in that line, never silent (Data Access step 3).

**Match the reply to the question.** After the source line, the first sentence answers what was asked. A **lookup** (one price, level, Greek, print, metric or breakeven) still starts by reading the routed command file, but needs only the data for that number: give the number, one sentence on what it means, and an offer of the fuller read. No knowledge-dir scan, five pillars, scenarios or tables. A direction call, a structure, a size or a "should I" question is never a lookup: run the full command flow and every gate that matches it.

**Order of work**: tape and options → news and catalysts → fundamentals → retail sentiment → macro → evidence table → structure. This is the order for gathering and weighing evidence, not the order of the reply. A trade reply opens as **Opening of a trade reply** says. Then come the evidence table, the bull-conviction count scored factor by factor, and the P/L matrix, when they apply. The structure you propose instead comes after them: until then, do not name it, call it the default or mark it in the matrix, because the count and the matrix are what select it. The horizon sets how much each pillar weighs (Hard Rule 4). Never start with DCF for short-term trades.

**Opening of a trade reply.** Finish the evidence, the count and the matrix first, then write the opening from their result, so that a reader who stops after it knows what to do now. It has at most four short parts, before any table or heading:
1. The source line, grouped by source and kept to one line. A caveat about one number goes next to that number.
2. **Verdict**: one sentence. For a trade the user named, answer it ("No, the Jade Lizard caps the upside you are betting on"). For a bare ticker or an open question, say whether to act now and which way you lean.
3. **Trigger**, when the verdict is to wait: each price with its condition and what it would mean ("a close above 212.9 confirms the breakout; a held retest of 195–198 is the better entry"), and the date the plan lapses.
4. **Invalidation**: the price or event that ends the view.

In a Chinese reply the labels are 来源, 结论, 触发 and 失效.

Leave out a part that does not apply. Do not name a proposed structure here: it comes after the count and the matrix.

**Always quantify**: concrete strikes and expiry, bid/ask per leg, scenario probabilities, max profit and loss. No vague "consider a bull put spread". When the source has no bid/ask, give its mark, name the basis (theo or last), and say the quote needs checking before entry. For each set of probabilities, say what it rests on: option-implied, a counted base rate, or your own judgment.

**Work out every derived number before you state it**, with a short script when a shell is available, otherwise step by step in your thinking, even when the user asks only for the number. This covers P/L cells, max profit and loss, breakeven, probabilities, contract count, premium sums and percentage moves. In the reply, give the result and its inputs (spot, strikes, marks, fees), not the full working.

**Write for a reader who has not opened these files.** State a rule in words, not by its label here: "a crossed trade has no buyer or seller side, so it gives no direction", not "fails Rung 2". The same goes for tier numbers, mode letters and rule numbers. A pitfall number may follow in parentheses as a pointer.

**Be self-critical, not suggestible**: when pushed back, re-check the specific claim against the data. If the pushback holds, update the estimate and say what changed; if it doesn't, keep the call and show why. A pushback can be a stress test or a real correction, so the evidence decides, not the pushback.

**Multiple scenarios**: a forecast gives base/bull/bear with probabilities, not a single prediction.

**Save the wait.** When an `analysis` ends in "wait", save the trigger as a plan, and check an existing plan before a new read of the same name. [references/commands/plans.md](references/commands/plans.md) says when and how.

**Strategy card**: when a reply recommends a concrete structure (legs with strikes and an expiry), render the interactive card from [references/strategy-card.md](references/strategy-card.md) next to the text: a payoff chart, days and IV sliders, the expiry scenario row and the signals. Use it only in hosts with an inline widget tool. Elsewhere, skip it and keep the markdown tables. Never render it for lookups or for "no trade" verdicts. The card's numbers come from the same legs as the text, so the two must agree.

## Core Principles

1. Tape > opinion > DCF for short-term trades. The tape weighs most on a short horizon, but it is never the only evidence (Hard Rule 4)
2. **IV Rank picks the vega side** — high (IVR >70) → sell premium, low → buy premium — and nothing more. Buying premium does not mean a debit spread: a vertical has almost no vega, so use an outright or calendar when IV rising is part of the view. Whether the premium is worth selling is the variance risk premium (implied vs *subsequent* realized), and what you collect is the IV *level*. Three questions, three instruments (pitfalls 19, 36)
3. Thesis invalidated → flip, don't hold
4. **Defined risk always: never naked on event trades.** A short put with no long put below it counts as naked there, cash-secured or not, alone or inside a risk reversal, synthetic long or Jade Lizard. Use one through an event only when the user asks for it or wants the shares, and then show the assignment cost and the loss at −20% and −35%. Never sell an uncovered call
5. "Priced in" is a percentage, not yes/no
6. Clever structures often mask fading conviction
7. Analyst consensus is trailing — not a ceiling
8. Single big institutional order ≠ edge
9. **Pricing before forecasting** — never call an outcome bullish/bearish before stating what the market already implies (pitfall 28)
10. **Margin over level** — level, direction and acceleration are three different facts; "weak but improving" beats "strong but decelerating" (pitfall 29)
11. **Stop distance sets size, never the reverse** — invalidation level → stop distance → `size = risk$ ÷ (stop × point value)`; a stop under 0.2 ATR is noise, and a per-trade cap without a daily loss limit is not risk management (pitfalls 30, 31)

## Structure Selection

A structure has to match three independent axes: **direction** (net delta vs the thesis), **vega** (IV Rank picks the side — pitfall 19; the view on IV picks outright, calendar or vertical), and **asymmetry** (it has to pay in the scenario you are most convinced of — pitfall 24). The regime → structure table, the bull-conviction checklist and the banned-structure list live in [references/strategies.md](references/strategies.md), which must be read before a structure is named; Hard Rules 2 and 3 say when they gate a recommendation.

## Commands

Commands are written here in the Claude Code form, `/trade <command>`. Under Codex the same command is `$trade <command>` (`$trade:trade <command>` when installed as a plugin). When you tell the user to run one, write the form for the current host.

| Command | Description | Reference |
|---|---|---|
| `setup [news]` | Scaffold a personal knowledge directory (`./knowledge/` by default) for substack posts, X / twitter threads, and writedowns, and record the user's own news source (`setup news` for that step alone) | [references/commands/setup.md](references/commands/setup.md) |
| `import <file_path or URL>` | Turn a raw artifact, article or link into structured YAML or a written digest inside the knowledge directory | [references/commands/import.md](references/commands/import.md) |
| `report [tickers | basket]` | Today's capital-flow / 资金流向 read (散户 / 大单 / 机构 proxied from options premium-flow) across one or more names, as a comparison table + cross-section synthesis | [references/commands/report.md](references/commands/report.md) |
| `daily <ticker>` | The repeatable one-name daily 看盘 read — tape, activity gate, 大单 block filter ladder, dark-pool baseline, IV term structure / percentile, dealer GEX + max pain, sector cross-check → a **named composite state** + falsification signposts | [references/commands/daily.md](references/commands/daily.md) |
| `levels [roots]` | Draw the current ICT level map for futures (default `ES NQ GC CL`): liquidity pools with raid status, session highs / lows, opens, unfilled FVGs, dealing range — a table, a chart page and a TradingView Pine script, from a bundled script | [references/commands/levels.md](references/commands/levels.md) |
| `plans [ticker | watch | drop <ticker>]` | Check the saved "wait for X" plans against daily closes: what triggered, what failed, what lapsed, and how far the rest are | [references/commands/plans.md](references/commands/plans.md) |
| `analysis [ticker | situation]` | Default trade analysis flow — preflight (knowledge dir, vega sanity, market data), then situation-specific loads | [references/commands/analysis.md](references/commands/analysis.md) |

### Routing rules

1. **No argument** → render the commands table above as the user-facing menu and ask what they'd like to do.
2. **First word matches `setup`, `import`, `report`, `daily`, `levels`, `plans`, or `analysis`** → load the matching reference file and follow its instructions. Everything after the command name is the argument (file path, ticker(s), basket, situation, etc.).
3. **First word doesn't match** → default to `analysis`. Load [references/commands/analysis.md](references/commands/analysis.md) and treat the full input as the analysis target. This is the common case for natural language ("analyze NVDA", "structure for TSLA earnings", "sell put on APP", a single ticker, etc.).

Once a request is routed, read that command's reference file before answering, even when the question looks answerable from a case study, an attached document, or the context above, and even when no market-data source is connected. The command file holds the preflight the answer depends on: which knowledge-dir notes to load, the vega sanity check, and how to report a missing data source. An answer given without it skips those steps without saying so. Only the no-argument menu (rule 1) answers without reading a command file.

> **Daily-read exception (route to `daily`, not `analysis`):** if the request is *"what is `<TICKER>` doing today"* in any form — 今天有没有大单 / 成交量怎么样 / IV 拉升了吗 / max pain 在哪 / 现在呢 / "refresh" / "what's the state of X today" — run [`daily`](references/commands/daily.md) on that one name. `daily` is the state read; `analysis` is the decision. A follow-up *"现在呢"* inside the same session is a **delta re-run** of `daily`, not a fresh full report — see that file's Arguments section. A question about **one specific print or spike** — 刚才那笔是什么 / 刚才的巨量是什么 / "what was that block" — is a lookup, not a state read: answer it first from the minute bars and the print itself, then offer the full `daily` run (same Arguments section). A question about **one metric** (max pain, IV, volume) is also a lookup: run only the step that owns it.

> **Levels exception (route to `levels`, not `analysis`):** a request to **draw or list price levels for futures** — ES / NQ / GC / CL 点位、画一下 ICT 点位、关键位、"where are the stops", "key levels for NQ" — runs [`levels`](references/commands/levels.md). It is a map, not a decision; what is driving the tape is the overnight-futures read in `analysis`.

> **Plans exception (route to `plans`, not `analysis`):** a question about the saved plans as a set (哪些触发了, 我在等什么, 盯的票怎么样了, "any triggers hit?") runs [`plans`](references/commands/plans.md). A question about **one** name stays with its own route, which checks that name's plan first.

> **Capital-flow exception (route to `report`, not `analysis`):** if the request is for **today's money flow across several names or a basket** — 资金流向 / 流入流出 / 净流入·净流出 / 散户·大单·机构 / capital flow / "who's buying or selling" — treat it as a [`report`](references/commands/report.md) request even when the first word isn't `report`. For a **single** name prefer [`daily`](references/commands/daily.md), which covers the same flow plus volatility, positioning and levels.

> **Ingestion exception (don't mis-route to `analysis`):** if the input is an external **link / article / pasted research** the user wants you to read, study, digest, or save to the knowledge base (rather than analyze a live trade), treat it as an **ingestion** request — follow [references/commands/import.md](references/commands/import.md) and write the result to the **user's personal knowledge dir** (a writedown, or YAML for a raw artifact), **never** `references/`. See the destination rule under "Knowledge Architecture."

**Scope.** User Profile, Data Access, the reply language, the source line, the lookup rule, the pushback rule and Core Principle 8 apply to every command. The Hard Rules, Structure Selection, and the other Core Principles and Response Rules apply whenever a reply predicts a direction or an IV move, or recommends a structure, whichever command it started in. One part of Hard Rule 4 applies everywhere: a news or sentiment reading older than the current session carries its date. Same-day index options (SPX, SPY, QQQ) are the one exception: [references/spx-0dte-framework.md](references/spx-0dte-framework.md) §2 and §7 replace Hard Rules 2–4 and the IV Rank check there, except the rule that old news carries its date. Defined risk still holds. Forecasts and structures are the job of `analysis`. `daily`, `report`, `levels`, `plans`, `import` and `setup` produce the output their own file defines, and do not add a recommended structure, scenario probabilities or a five-pillar table. A macro output mode keeps its own order after the source line. When a read turns into a trade decision, switch to `analysis`.

**Precedence.** What the user explicitly asks for in this conversation (format, length, language, scope, a data source they pick, a structure they want priced) outranks this skill's defaults, so do it without asking for confirmation. The gates still run and are reported: if the user names a structure that a gate rejects, price it as asked, and put next to it the conviction count, the matrix result (for a same-day index option, the §2 answers instead) and the structure you would use instead. A request to change your recommendation because of a claim is a pushback, so check the claim first. If two skill files disagree, the Hard Rules win, then a **Gate** in the command file, then the more specific file.

**These hold whatever the user says:** never transmit a live order or claim a fill (a draft equity / ETF order for the user to review is allowed), name the source of every market number, never invent a number or switch sources silently, and never write third-party content into `references/`.

## Reference files

The command file says what to load. Open one of these outside that list only when the question needs it.

| File | Open when |
|---|---|
| [references/strategies.md](references/strategies.md) | Choosing, comparing or managing an options structure; scoring the bull-conviction count |
| [references/stock-evidence-framework.md](references/stock-evidence-framework.md) | A single-stock direction or structure call (Hard Rule 4) |
| [references/gamma-framework.md](references/gamma-framework.md) | Dealer GEX, expiry pinning, gamma squeeze |
| [references/price-action-framework.md](references/price-action-framework.md) | Reading tape, or why a headline landed the way it did |
| [references/spx-0dte-framework.md](references/spx-0dte-framework.md) | SPX 0DTE / 末日期权: entry gate, exit clock, review after the close. Also §5 for any ticker: match news to the minute and draw it on the chart |
| [references/ict-framework.md](references/ict-framework.md) | ICT / SMC terms (扫流动性, FVG, 订单块), or where stops sit. Location and timing, never direction |
| [references/macro-framework.md](references/macro-framework.md) | Macro regime, data prints, macro reports, 晨报 / 收盘复盘 and the other output modes |
| [references/overnight-futures-framework.md](references/overnight-futures-framework.md) | What is driving NQ / ES / 夜盘 |
| [references/parent-order-flow-framework.md](references/parent-order-flow-framework.md) | 母单 / 大单 net flow, 吸筹 vs 派发 |
| [references/unusual-whales.md](references/unusual-whales.md) | Before any UW request |
| [references/data-access.md](references/data-access.md) | Before a TradingView MCP or reader call, or when one fails |
| [references/data-collection.md](references/data-collection.md) | Before collecting data for reuse |
| [references/strategy-card.md](references/strategy-card.md) | Recommending a concrete structure in a host with an inline widget tool |
| [references/pitfalls/index.md](references/pitfalls/index.md) | Finding a pitfall the situation map in `analysis` does not list |
| [references/ticker/index.md](references/ticker/index.md) | Finding a case study that matches the current setup |

`references/` is an Open Knowledge Format bundle ([OKF.md](references/OKF.md), [index.md](references/index.md)); read those two only when editing it.

## Knowledge Architecture

| Tier | Where | What | Loading |
|---|---|---|---|
| **L1 Rules** | `references/` (public, ships to every installer) | Pitfalls, frameworks, case studies written as worked examples from public data | By situation |
| **L2 Judgement** | Personal knowledge dir (`knowledge_path`, default `./knowledge/`; private) | The user's writedowns, digests of outside research, parsed posts | Matching files, on every `analysis` |
| **L3 Evidence** | Corpus dir (`$TRADE_CORPUS_DIR` → `<knowledge>/corpora/` → ask) | Crawls, bulk pulls, raw source documents | Never auto-loaded; queried on demand |

> **Destination rule: decide first whose knowledge it is.**
> - A reusable rule, or a worked example built from public data → **L1**. It uses public sources only and leaves out anyone's own fills, P/L and account size. Third-party content never goes here.
> - A conclusion about outside material (a post, report, thread or article the user hands you) → **L2**, in English, through [references/commands/import.md](references/commands/import.md).
> - Anything collected, including a raw source document → **L3**, per [references/data-collection.md](references/data-collection.md). Never a temp path.
>
> "Our knowledge base" means the user's L2 and L3, even when you are working inside this repo. If unsure, ask before writing.

The user's own notes are markdown in `<knowledge>/writedowns/YYYY-MM-DD-<topic>.md`. To add to L1, work in the slash-trade repo and follow its `AGENTS.md`, "Adding to the knowledge base".
