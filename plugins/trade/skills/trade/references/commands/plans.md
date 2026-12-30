---
type: Command Reference
title: "/trade plans [ticker | watch | drop <ticker>]"
description: Saved trade plans — the trigger, structure, maximum entry price, invalidation and lapse date behind a "wait" verdict. How to save one, check them all against daily closes with a bundled script, and answer a repeat question from the plan instead of from scratch.
tags: [command, plans, triggers, invalidation, follow-up, watch]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-30T01:00:00Z" }
---

# /trade plans

Most reads end in "wait for X". A plan is that X, saved so that it can be checked. There is one file per ticker, `<knowledge>/plans/<TICKER>.md`, and it holds the current plan only.

| Input | Do |
|---|---|
| `plans` · 哪些触发了 / 我在等什么 / "any triggers hit?" | [Check them all](#check-the-plans) |
| `plans <TICKER>` | Check that one, then show its plan in full |
| `plans watch` · `plans watch off` | [One daily check after the close](#watch) |
| `plans drop <TICKER>` | Set `x-trade-status: dropped` and add a History line with the date. Keep the file |

## Check the plans

```bash
python3 <skill dir>/scripts/plans.py --write [TICKER ...]
```

The script reads every open plan, pulls daily bars from Unusual Whales and applies each rule to every regular session that has **closed** since the plan was written. `--write` records a status change in the plan file. Its only other output is the table it prints. `NEW` marks a change that this run found.

- **No Unusual Whales key, or `NOT CHECKED`:** pull the daily bars from the next source that has them (Data Access in [`../../SKILL.md`](../../SKILL.md)), save them as JSON in the shape `plans.py --help` shows, and rerun with `--bars`. Leave out a session whose bar is not final: if its last trade time or its volume shows a snapshot from before the close, that is not a close, so say that the session is unconfirmed. Never judge a rule from the last price alone.
- **`BY HAND`:** the script cannot test that condition. Check it yourself, or say that it was not checked.
- **`BAD PLAN`:** fix the file's format from what it says, and rerun. Do not change its levels.
- **A gap close to a split ratio** (a half, a third): check for a split before you report a trigger, and restate the levels if there was one.

Reply with the source line, then what changed: triggered, invalidated and lapsed plans first, each with its date and close. Then list the waiting plans, nearest trigger first, with the distance. Keep it to one table. A trigger is a reason to look again, not an entry, so offer the full read on that name. With nothing changed, say so in one sentence above the table. Do not run any other analysis.

## Save a plan

Save one at the end of an `analysis` when all of these hold:
- the verdict is to wait, and at least one trigger is a price that a daily close can test
- it is about one stock, ETF or index, and not a same-day option
- the knowledge dir exists (the path from the [`analysis.md`](analysis.md) preflight). Create `plans/` in it if needed

Copy [`templates/plan-template.md`](templates/plan-template.md). Take every number from the reply, so that the file and the text agree. `x-trade-read-at` is the time of the price you used, not the time you write the file. Write the file in English. Then run `plans.py <TICKER>` without `--write`: it must list the plan as `waiting`.

- **Replacing a plan:** overwrite the old one and keep its History, with one new line: the date, what the old plan waited for and why it changed.
- **Never record** a position, a fill, a size or an account value, even if the user mentioned one.
- **Never commit it**, and do not edit an `index.md` for it.
- **In the reply**, add one line at the end: the plan is saved, and where. If there is no knowledge dir, say that the plan was not saved and that `/trade setup` creates one. If this is the first file in `plans/`, also mention `/trade plans watch`.

### Rules the script can test

Each rule is one line of JSON under `x-trade-triggers` or `x-trade-invalidation`. Any one trigger is enough. Any one invalidation ends the plan.

**A two-sided wait** ("above 192.3 I buy, below 180 I short") has a trigger on each side. Put both under `x-trade-triggers`, name each by its direction, and leave `x-trade-invalidation:` empty. A level that would start the opposite trade is a trigger, not an invalidation.

| `when` | Needs | Met when |
|---|---|---|
| `close_above` / `close_below` | `level` | A session closes beyond the level |
| `hold` | `zone: [low, high]` | Price dips into the zone, no session closes below it, and a session closes above `reclaim` (default: the top of the zone) |
| `reject` | `zone: [low, high]` | The mirror: price rallies into the zone and a session closes below `reclaim` (default: the bottom of the zone) |
| `manual` | `text` | Never by the script. For news, volume that dries up, a ratio or an intraday condition |

Optional on any price rule: `min_volume` (shares in that session) and `closes` (that many sessions in a row).

## A question about a name that has an open plan

Run this before the rest of the `analysis` preflight, when `plans/<TICKER>.md` exists with the status `waiting` or `triggered`.

1. Run `plans.py --write <TICKER>`. Pull the latest price too, because the script sees completed sessions only.
2. Look for what is new since `x-trade-read-at`: dated company news, filings, a sector or macro event, and an earnings date inside the plan.
3. **Give the short reply when all of these hold:**
   - the user sent a bare ticker, or asked how it stands (现在呢, 触发了吗, "any change?")
   - the plan is still `waiting`, and the latest price has not crossed a trigger or an invalidation level
   - nothing new came up that bears on the plan
   - the plan was written within the last five sessions

   The reply is the source line, "the call is unchanged" with the plan's date, the price then and now, the distance to each trigger and to the invalidation, the lapse date, and an offer of the full read. Keep it to about ten lines and one table at most. It repeats a recorded call and makes no new one, so the five pillars, the count and the matrix are not rerun. Say that they date from the plan. If news could not be checked, say that too.
4. **Otherwise run the full `analysis`**, and say in the verdict what happened to the plan and what is different now. A structure in a triggered plan gets a fresh price: if it now costs more than the maximum entry price, the entry is missed, so say that and do not raise the limit to fit.

The user's own words win: 重新分析, "full", or any question the plan does not answer goes to the full `analysis`.

## Watch

One scheduled check covers every plan. Never create one per ticker, and create it only when the user asks for it.

1. Use the host's scheduler for tasks that run **on this computer**, because a cloud task cannot read the plan files. If there is none, say so: the user can run `/trade plans` by hand after the close.
2. Look for an existing plan check first, and keep that one.
3. Schedule it on weekdays at 16:30 New York time, converted to the scheduler's time zone. Its prompt is: run `/trade plans`; report plans marked `NEW`, and plans that lapse on the next session; otherwise reply with one line saying nothing changed; never place or stage an order.
4. Tell the user when it runs. `plans watch off` turns it off.
