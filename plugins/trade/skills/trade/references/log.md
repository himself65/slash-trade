---
type: Changelog
title: Trade Knowledge Base — Change Log
description: Chronological history of the curated trade knowledge bundle — pitfalls, case studies, and frameworks added over time.
tags: [log, changelog, history]
timestamp: 2026-12-23T20:00:00Z
---

# Change Log

OKF reserved `log.md` — chronological history of this knowledge bundle, most recent first. Append a dated entry whenever you add or materially revise a concept (see [`OKF.md`](OKF.md) conformance checklist).

## 2026-12-23 — Release v1.1.0

- **Framework.** [`spx-0dte-framework.md`](spx-0dte-framework.md): same-day SPX options. A 245-session test found no edge in fixed butterflies, exit rules or GEX strikes, and found that prior-day gamma does track the afternoon range. Adds an entry gate, an exit clock, a minute-level news check and a post-mortem order. Routed from `commands/analysis.md`.
- **Data notes.** [`unusual-whales.md`](unusual-whales.md) §6: which SPX root each endpoint wants, and 429 handling in bulk pulls. [`gamma-framework.md`](gamma-framework.md): GEX on SPX 0DTE is for range, not for a pin strike.

## 2026-12-23 — Release v1.0.0

- **Skill.** One `trade` skill with six subcommands: `setup`, `import`, `report`, `daily`, `levels` and `analysis`. See [`../SKILL.md`](../SKILL.md).
- **Library.** 42 [pitfalls](pitfalls/index.md), 15 [case studies](ticker/index.md) written as worked examples from public data, and the frameworks listed in [`index.md`](index.md).
- **Hosts.** One plugin directory serves Claude Code and OpenAI Codex.
