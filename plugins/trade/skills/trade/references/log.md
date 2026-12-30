# Change Log

OKF reserved `log.md` — chronological history of this knowledge bundle, most recent first. Append a dated entry whenever you add or materially revise a concept (see [`OKF.md`](OKF.md) conformance checklist).

## 2026-12-29

- **v1.6.0 · Command.** [`commands/plans.md`](commands/plans.md): an analysis that ends in "wait" now saves its trigger, invalidation and lapse date in the user's knowledge dir. `/trade plans` checks them against daily closes with `scripts/plans.py`, and a repeat question on the same name starts from the plan.
- **v1.5.1 · Replies.** [`../SKILL.md`](../SKILL.md): a bare ticker, link or file no longer decides the reply language; the session, the user's saved preference and any pasted text do. A trade reply opens with the source line, the verdict, the trigger and the invalidation, before any table.
- **v1.5.0 · Framework.** [`gamma-framework.md`](gamma-framework.md): a 3,939-session SPX test. Negative GEX goes with larger next-day moves in both directions, and DIX ≥ 45% adds no measurable edge in a pullback. Adds the dealer gamma sign in a squeeze.
- **v1.5.0 · Block reading.** [Pitfall 32](pitfalls/32-multi-leg-share-before-block-direction.md) and [`commands/daily.md`](commands/daily.md): next-day open interest proves a block was opened, not its direction, so look for the matching leg. A price holding at a dark-pool print does not identify the buyer.
- **v1.4.0 · Script.** `scripts/news_tape.py` draws one trading day with the headlines on the price line, for any ticker. Headlines come from the user's own feed, set with a `news_source:` line that `/trade setup` asks for (`/trade setup news` for that step alone). [`spx-0dte-framework.md`](spx-0dte-framework.md) §5 uses it.
- **v1.3.0 · Framework.** [`spx-0dte-framework.md`](spx-0dte-framework.md): a scheduled event has to pass a history check and a pricing check before it counts as a driver. Adds a 576-session comparison: SPY moves no more after FOMC minutes than on an ordinary afternoon, while rate-decision days move about 2.5 times as much.

## 2026-12-27

- **v1.2.0 · Format.** The bundle now targets OKF v0.3. `generated: { by, at }` replaces `timestamp`. Only the root [`index.md`](index.md) keeps frontmatter, and it now carries bundle metadata. Date headings in this log are plain dates. See [`OKF.md`](OKF.md).
- **v1.2.0 · Case studies and writedowns.** The trade's state moves from `status` to `x-trade-status`, because OKF reserves `status` for the document's lifecycle.
- **v1.2.0 · Commands.** `/trade import` records the source of a digest in `sources`. Notes in the older format still load, and `/trade setup` does not rewrite them.

## 2026-12-23

- **v1.1.0 · Framework.** [`spx-0dte-framework.md`](spx-0dte-framework.md): same-day SPX options. A 245-session test found no edge in fixed butterflies, exit rules or GEX strikes, and found that prior-day gamma does track the afternoon range. Adds an entry gate, an exit clock, a minute-level news check and a post-mortem order. Routed from `commands/analysis.md`.
- **v1.1.0 · Data notes.** [`unusual-whales.md`](unusual-whales.md) §6: which SPX root each endpoint wants, and 429 handling in bulk pulls. [`gamma-framework.md`](gamma-framework.md): GEX on SPX 0DTE is for range, not for a pin strike.
- **v1.0.0 · Skill.** One `trade` skill with six subcommands: `setup`, `import`, `report`, `daily`, `levels` and `analysis`. See [`../SKILL.md`](../SKILL.md).
- **v1.0.0 · Library.** 42 [pitfalls](pitfalls/index.md), 15 [case studies](ticker/index.md) written as worked examples from public data, and the frameworks listed in [`index.md`](index.md).
- **v1.0.0 · Hosts.** One plugin directory serves Claude Code and OpenAI Codex.
