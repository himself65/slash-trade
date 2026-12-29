# Trade

> [!WARNING]
> This project is for educational and informational purposes only. Nothing here constitutes financial advice. Always do your own research and consult a qualified financial advisor before making investment decisions.

A personal plugin marketplace for Claude Code and OpenAI Codex, housing one options-trading skill — backed by a curated [Open Knowledge Format (OKF)](plugins/trade/skills/trade/references/OKF.md) library of 42 pitfalls and case studies (INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE). Layout follows the [`himself65/finance-skills`](https://github.com/himself65/finance-skills) convention.

## Quick Start

### Claude Code — Install the plugin

```bash
npx plugins add himself65/slash-trade
```

### Claude Code — Install just the skill

```bash
npx skills add himself65/slash-trade
```

### OpenAI Codex — Install the plugin

```bash
codex plugin marketplace add himself65/slash-trade
codex plugin add trade@trade
```

Codex lists the skill as `trade:trade`. The reliable way to start it is to type `$`, pick it, and add the command or question, for example `$trade:trade daily NVDA`. A plain-language request can select it too, but since version 0.176.0 Codex CLI shows the model only skill names and locations by default, not descriptions, so a request is matched on the name `trade` and can miss. If that happens, do one of these:

- Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart Codex. This turns descriptions on for every installed skill.
- Add one line to `~/.codex/AGENTS.md`: `Use the trade:trade skill for US stock and options questions, futures levels, macro reads, and trading research I ask you to read or save.`

`codex plugin marketplace upgrade` refreshes the marketplace when a new release lands.

### Other agents

```bash
npx skills add himself65/slash-trade -a <agent-name>
```

### Local development install (from a clone)

```bash
git clone https://github.com/himself65/slash-trade.git ~/slash-trade
ln -s ~/slash-trade/plugins/trade/skills/trade ~/.claude/skills/trade
# Codex: register the clone as a local marketplace instead
codex plugin marketplace add ~/slash-trade && codex plugin add trade@trade
```

Contributor instructions for coding agents live in [`AGENTS.md`](AGENTS.md); `CLAUDE.md` imports it.

## Available Skills

### Trade (`trade`)

Multi-leg options trading assistant with concrete strikes, IV-aware structures, and probability-weighted scenarios.

| Skill | Description |
|---|---|
| [trade](plugins/trade/skills/trade/) | Options trading knowledge base — 42 pitfalls + case studies (INTC, Mag-7, APP, NOK, TSEM, CBRS, SNOW, MDB, VIX, SATS, 6981, MU, NQ, NBIS, BE) + structure-to-regime framework. Lazy-loaded, OKF-conformant. |

### News on the tape

One chart shows a day of trading with the headlines written on it: which ones the price moved on, and which move had no headline at all.

![SPY one-minute chart for 2026-12-29 with four headlines and one move without a headline marked on the price line](docs/news-tape-2026-12-29.svg)

*SPY, 2026-12-29. Price data: Unusual Whales one-minute candles. The headlines and the reaction windows were picked by hand. A headline next to a move shows timing, not proof of cause, and these moves are small.*

**Bring your own news feed.** The project ships no headlines and is not tied to a provider. To set it up:

1. **News:** pick a source you have access to that stamps headlines to the minute or better, such as your broker's news panel, a terminal or a squawk service. Ordinary web articles rarely carry a usable time. Run `/trade setup news` and name it, as a URL, a file path or a name. The skill saves it as a `news_source:` line in `~/.claude/CLAUDE.md` (Claude Code) or `~/.codex/AGENTS.md` (Codex). You can also add that line by hand.
2. **Prices:** set `UNUSUAL_WHALES_API_KEY`, or export one-minute prices from another source to a CSV of `HH:MM,price` rows in New York time.
3. **Ask for it**, for example `/trade draw today's SPY tape with the news on it`. To run the script yourself, list the headlines in a JSON file ([the file behind the chart above](docs/news-tape-2026-12-29.json)):
   ```bash
   python3 plugins/trade/skills/trade/scripts/news_tape.py day.json --out day.svg
   ```
   Add `--bars prices.csv` to use your own prices.

The chart has no fields for positions or fills.

## Open Knowledge Format

The skill's knowledge base is an **[Open Knowledge Format (OKF) v0.3](plugins/trade/skills/trade/references/OKF.md)** bundle — a portable, vendor-neutral graph of markdown concept files with YAML frontmatter, navigable via `index.md` and version-controlled alongside the code. Each pitfall, case study, and framework is a typed concept.

- [`references/OKF.md`](plugins/trade/skills/trade/references/OKF.md) — type vocabulary, frontmatter schema, and conformance contract
- [`references/index.md`](plugins/trade/skills/trade/references/index.md) — the bundle root / graph entry point
- [`references/log.md`](plugins/trade/skills/trade/references/log.md) — chronological change history

Learn more about OKF: [Google Cloud announcement](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing/) · [spec & tooling](https://github.com/open-knowledge-format/open-knowledge-format).

## Bugs & Feature Requests

For any bug report or feature request, please email [himself65@outlook.com](mailto:himself65@outlook.com) and include the project name (`slash-trade`) in the subject line.

## License

Copyright (c) 2026 Alex Yang. Licensed under the [GNU Affero General Public License v3.0](LICENSE) (`AGPL-3.0-only`): you may use, change and share this project, but if you distribute a modified version or offer one over a network, you must publish its source under the same license.
