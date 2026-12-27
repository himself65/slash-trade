---
type: Trading Pitfall
title: Deep-ITM floor put baskets are exercise arbitrage, not put selling — strip them before reading put premium, the put/call ratio or a "sell put" block
description: Floor-crossed put prints with delta near -1, no time value and size near twice the open interest are a short stock interest arbitrage between desks; they inflate put premium several-fold, carry no view, and break the usual open-versus-close inference.
severity: HIGH
appliesTo: flow-analysis, block-flow, daily, report, options-flow, put-call-ratio, opex
tags: [deep-itm, floor-trade, short-stock-interest, exercise, early-exercise, open-interest, put-premium, mechanical-volume, 大单, attribution]
generated: { by: "project:slash-trade", at: "2026-12-17T23:59:00Z" }
---

## Deep-ITM floor put baskets are exercise arbitrage, not put selling

On some afternoons the largest "put blocks" in a name are floor crosses of puts that are 20–100% in the money. A flow feed tags some legs `bid_side / bullish`, and the day's put premium comes out at several times the call premium. Neither number contains a view. The prints are one arbitrage, run by trading desks against each other, and it runs across many names at once.

**Severity: HIGH (it fakes both the size and the sign of the day's put flow)**

**Why it matters**: a deep-ITM American put should be exercised early, because holding it gives up the interest on the strike. Some holders don't exercise. Exchange fee schedules name the trade that collects what they leave behind: a **short stock interest strategy**, defined in the PHLX pricing schedule as a transaction "involving the purchase, sale and exercise of in-the-money options of the same class", with its own fee cap. Desks buy and sell the same deep-ITM puts with each other in size, then exercise every long that night. The clearing house assigns those exercises at random across all short positions: the desks' new shorts and the shorts that were already there. Because some old longs did not exercise, some shorts go unassigned, and the desks now hold most of the short positions, so most of the unassigned ones are theirs. A hedged short deep-ITM put that is not assigned earns interest on the strike.

The arithmetic, for a 380-strike put with 402 contracts open and none of the old longs exercising: two desks trade 1,000 contracts with each other and exercise all 1,000. Those 1,000 exercises are spread over 1,402 shorts, so about 713 land on the desks and 287 on the old shorts. The desks keep about 287 unassigned shorts, 71% of the 402 that would otherwise all have stayed with the old shorts. Each unassigned contract, hedged with short stock, holds $38,000 of cash and earns about $4 a day at a 4% rate. The amounts per contract are small, the risk is close to nil, fees are capped, and the trade repeats across every deep-ITM strike in every name that has stale open interest.

What this does to the tape, from one session the day before a monthly expiry:

- A $200 software stock printed about $131M of put premium in its top 30 put prints, all of it in floor baskets with delta −0.84 to −1.0. Total put premium was $171M against $8M in calls. OTM put volume was about 4,800 contracts, below average.
- Its 380-strike put traded 2,520 contracts at an average 177.96 against intrinsic value near 178.3. Open interest in that contract was 402 before the session and had been 402 for two weeks, through four earlier sessions of 500 to 2,200 contracts each.
- The same afternoon, on the same two floors, seven other companies showed the same baskets. Print size divided by open interest was 2.02, 2.00, 2.00, 1.99, 1.98, 2.02, 2.00 on seven of the largest prints.

Read as flow, that session says "heavy put activity, large put sales deep in the money". The feed's `bid_side` tag is only where a negotiated price fell inside a quote several dollars wide.

The attribution to this strategy is an inference from the signature. The tape does not name the parties or show the exercise notices.

**How to apply**:

1. **Recognise the signature.** Treat a put print as this arbitrage when most of these hold:
   - floor execution (`report_flags` contains `floor`; `upstream_condition_detail` `slft` or `mlft`), usually on XPHO or XBOX
   - delta at or beyond −0.85
   - extrinsic value near zero: `|price − (strike − spot)|` under about 1% of spot. Legs in one basket print a little above and a little below parity
   - print size near **2× the contract's open interest**
   - several strikes and both the front and the next monthly expiry at one timestamp
   - afternoon, most often a Thursday or the session before an expiry
2. **Check other names before explaining this one.** Pull the same session's floor puts across the market (with UW: `/api/option-trades` filtered to puts, floor, delta at or beyond −0.85, sorted by premium). If unrelated large caps show the same baskets in the same minutes, the cause is not in the name you were asked about.
3. **Strip it before any aggregate.** Report put premium, put volume and the put/call ratio with these prints removed, and state the removed amount once. OTM premium and OTM volume by expiry give a quick clean number.
4. **Refuse the side tag.** `bid_side`, `ask_side` and `no_side` on these legs are not aggressor information. Do not net them, and do not read a deep-ITM "short put" as a level someone is willing to own: `strike − premium` equals spot, so there is no cushion and no premium collected.
5. **Do not apply the forced-open bound.** `ΔOI ≥ volume − 2 × prior_OI` assumes contracts survive to clearing. Here they are exercised the same night, so volume several times open interest leaves open interest unchanged. Confirm with the contract's daily history: open interest flat across repeated high-volume sessions is the tell.
6. **Ignore the IV on these prints.** Solving for IV from a price at or below parity returns several hundred percent. It is not a volatility reading.
7. **Say what it is in the output.** One line: floor exercise arbitrage, amount removed, no directional content. Then read the rest of the session.
8. **Two practical consequences for a holder.** A short deep-ITM put is likely to be assigned on such a day. A long deep-ITM put with no time value should be exercised or sold, since holding it hands the interest to someone else.

**What it is not**: a pre-expiry roll (a front-month ITM leg paired with a later expiry at similar strikes, which does move open interest), or a buy-write or conversion (`stock_multi_leg_volume` is near zero here, and no matching stock block prints).

**Cross-references**:
- [`35-mechanical-volume-not-opinion.md`](35-mechanical-volume-not-opinion.md) — the stock-side twin: settlement volume with no opinion in it
- [`32-multi-leg-share-before-block-direction.md`](32-multi-leg-share-before-block-direction.md) — filter packages before reading any block's direction
- [`02-single-flow-not-smart-money.md`](02-single-flow-not-smart-money.md) — one large print is not a signal; this is the case where it is not a position either
- [`17-dealer-flow-not-retail.md`](17-dealer-flow-not-retail.md) — options flow is dealer mechanics before it is anyone's view
- [`../commands/daily.md`](../commands/daily.md) — Step 3, Rung 3 and Rung 5 apply this filter
