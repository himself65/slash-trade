---
type: Convention
title: Strategy Card — Interactive Widget for a Recommended Structure
description: When and how to render the interactive strategy card (payoff chart, days and IV sliders, expiry scenarios, signals) beside a concrete structure recommendation; the data contract for strategy-card.html, the host fallbacks, and the rules that keep the card and the text in agreement.
tags: [output, widget, payoff, visualization, structure]
generated: { by: "project:slash-trade", at: "2026-12-23T20:00:00Z" }
---

# Strategy Card

A small interactive card that sits beside a structure recommendation, so the user can check the trade without re-reading the text. It answers one question: is this structure worth it, and when do I get out? The page is [`strategy-card.html`](strategy-card.html). You fill one JSON block, and the page computes the numbers in JavaScript.

## When to render

Render one card for each structure the reply **recommends**: concrete legs with strikes and an expiry, from `analysis` (or a `daily` read that the user turned into a trade, which goes to `analysis`). Render at most two cards per reply.

Do not render a card for:

- quote and lookup questions ("现价多少", "max pain 在哪"). For those, see [`../SKILL.md`](../SKILL.md) Response Rules, "Match the reply to the question".
- a "no trade" verdict, a watchlist, or a trigger that has no legs yet.
- `report`, `daily`, `import`, `setup`, or a macro output mode that does not end in a structure.

## Which host

| Host has | Do |
|---|---|
| An inline widget tool (`show_widget` in the Claude apps; run its read-me step first if the host requires it) | Render the card inline. This is the default. |
| An Artifact or page-publishing tool, and the user asks to keep or share the card | Publish the same page, wrapped as a standalone document: `<!doctype html>`, charset and viewport metas, and `<html style="color-scheme: light dark">` so the page background follows the theme. The card already carries light and dark fallback colors. Without `color-scheme`, a dark-mode viewer gets light text on a white page. |
| Neither (for example Codex CLI or a plain terminal) | Skip the card. The markdown tables in the text carry the read. If the user asks for the card, write the filled page, wrapped as above, to a working directory and give them the path. Never write it into the knowledge dir or this repo. |

## How to fill it

1. Read [`strategy-card.html`](strategy-card.html).
2. Replace **only** the JSON inside `<script type="application/json" id="tc-data">`. Leave the markup, styles and script unchanged, because the page computes every number shown from that JSON.
3. Pass the whole page as the widget code.

### Data contract

| Field | Type | Meaning |
|---|---|---|
| `lang` | `"zh"` \| `"en"` | UI label language. Mirror the language of the user's message. Options terms (strategy names, `call wall`, `BE`) stay English in both. |
| `ticker` | string | Underlying symbol. |
| `structure` | string | Structure name in English, with the expiry, e.g. `Jan-15-27 175/210 bull call spread`. |
| `source` | string | The source line in short form: provider, data time and session, and the pricing basis. For example `UW chain + GEX · 11/4 close 178.48 · mark = UW theo (no NBBO) · fees included`. |
| `spot` | number | Underlying price the card is anchored on. It must be the price named in `source`. |
| `legs[]` | array | One object per leg: `type` (`call` / `put` / `stock`), `strike`, `qty` (signed: + long, − short; contracts, or 100-share lots for stock), `dte` (calendar days from today to that leg's expiry), `mark` (per-share price paid or received; the entry price for stock), and `iv` (decimal; used only if the page can't solve an IV from `mark`). |
| `fees` | number | **Entry** fees in dollars for one unit of the structure (for example $0.65 per contract plus $0.025 OCC per leg, so $1.35 for a two-leg spread). They are added to the cost, so every cost, max-loss and BE figure is net of fees. |
| `levels[]` | array | Up to four extra chart lines: `price`, `label` (short), `kind` (`stop` red, `target` green, `level` gray). Spot and BE are drawn automatically. Pick the levels the thesis depends on, such as the invalidation level and the wall nearest to a short strike. |
| `scenarios_pct` | number[] | Optional. Spot moves for the expiry P/L row, 5–7 values. The default is `[-10,0,10,20,35]` for net-long delta and `[-35,-20,-10,0,10]` for net-short delta. For a ≥ 4-conviction setup, include the Hard Rule 3 columns (0, +10, +20, +35, +50 in the conviction direction). |
| `signals[]` | array | Two to four chips: `kind` (`entry` / `stop` / `target` / `check`) and `text`, each under about 20 characters. Mirror the language of the chat. |

`mark` is the price you expect to trade at. Use the NBBO mid when you have bid and ask; UW's chain payload carries `theo` and `last_price` but no bid/ask. When the mark is not a mid, say so in `source`.

## What the page computes

- **Per-leg IV**: it solves Black-Scholes (European, no dividend, r = 0) so that each leg's model value equals its `mark` at today's spot, and falls back to the `iv` field when no solution exists. So T+0 P/L at spot is minus the fees, by construction. r = 0 matches UW `theo` values to within about $0.10.
- **Cost / credit, max profit, max loss and BE**, all at the front expiry, from a price grid running from 0 to 3× spot. Unbounded tails show as unlimited.
- **The payoff chart**: the solid line is P/L at the front expiry. The dashed line is P/L at the slider state (days from now, and an IV shift added to every leg).
- **The scenario row**: expiry P/L at each `scenarios_pct` move. Losing cells are red.

For calendars and diagonals, "expiry" means the front expiry, and the back legs are valued with Black-Scholes at that date. The IV slider stands in for a term-structure shift there, so treat that line as approximate.

## Rules

- **The card and the text show the same numbers.** The page computes cost, max P/L and BE from the legs, and you can't read its output. So compute the text's figures from the same legs, marks and fees: cost = Σ qty × mark × 100 + fees; for a debit vertical, max loss = cost, max profit = width × 100 − cost, and BE = long strike + cost / 100 (calls) or − cost / 100 (puts); for a credit vertical, max profit = credit, max loss = width × 100 − credit, and BE = short strike − credit / 100 (puts) or + credit / 100 (calls). A figure the text gets from somewhere else (a broker screen, an older mark) is a mismatch: fix the JSON or the text before sending. For a calendar, a diagonal or any structure with more than one expiry, do not estimate max profit or BE. Run a short script that repeats the page's model: solve each leg's IV from its `mark` (Black-Scholes, r = 0, no dividend, time = `dte`/365; use the leg's `iv` if no solution exists), value every leg at the front expiry over a price grid from 0 to 3× spot, subtract the cost including `fees`, and read off max profit, max loss and BE. If P/L is still rising or falling at the top of the grid, that side is unlimited. Mark these figures as model values. If you cannot run code, give the cost, and say that max profit and BE are on the card, or are not computed when no card is shown.
- **The card supplements the text and never replaces it.** The text still opens with the source line and the conclusion, gives bid/ask for each leg (or the named mark when the source has none), and carries the base / bull / bear probabilities and the three-axes / vega checks. When the card is shown, the text can drop the payoff table of that one structure. It keeps the base / bull / bear probabilities and, at conviction ≥ 4, the Hard Rule 3 matrix that compares the candidates. Without the card, keep all the tables.
- **One structure per card.** To compare candidates, render a second card, or put the comparison in a markdown table.
- **No positions or account data.** The card shows the recommended structure, never the user's fills, cost basis or size, unless the user asked for that (and then it stays in the chat, never in a repo file).
- **Sized per unit.** `qty` describes one unit of the structure (for example 1 / −1). Sizing belongs in the text, derived from the stop distance (Core Principle 11).
