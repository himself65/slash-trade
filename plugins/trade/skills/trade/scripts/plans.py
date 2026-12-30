#!/usr/bin/env python3
"""Check saved trade plans against completed daily bars. Used by /trade plans (references/commands/plans.md).

  plans.py [TICKER ...]            check the open plans (all of them by default)
  plans.py --write [TICKER ...]    also record a status change in the plan file
  plans.py --all                   list closed plans too
  plans.py --bars bars.json        use supplied bars instead of Unusual Whales:
                                   {"NBIS": [{"date","open","high","low","close","volume"}, ...]}
  plans.py --dir DIR               the plans directory (default: <knowledge>/plans)

Standard library only. Market data is read with GET requests; --write edits plan files and nothing else.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, pathlib, re, sys
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True  # leave no __pycache__ in the installed skill
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ict_levels as uw  # noqa: E402  (key resolution and GET helper)

ET = ZoneInfo("America/New_York")
OPEN = ("waiting", "triggered")
STATES = OPEN + ("invalidated", "lapsed", "dropped")
KINDS = {"close_above": {"level"}, "close_below": {"level"}, "hold": {"zone"}, "reject": {"zone"}, "manual": {"text"}}


class BadPlan(Exception):
    pass


def num(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise BadPlan(f"{what} must be a number, got {v!r}")
    return float(v)


def rule(line, where):
    try:
        r = json.loads(line)
    except ValueError as e:
        raise BadPlan(f"{where}: not a one-line JSON object ({e})")
    k = r.get("when") if isinstance(r, dict) else None
    if k not in KINDS:
        raise BadPlan(f"{where}: `when` must be one of {', '.join(KINDS)}")
    if not r.get("name"):
        raise BadPlan(f"{where}: `name` is missing")
    if KINDS[k] - r.keys():
        raise BadPlan(f"{where}: {k} needs {', '.join(KINDS[k])}")
    if "level" in KINDS[k]:
        num(r["level"], f"{where}: level")
    if "zone" in KINDS[k]:
        z = r["zone"]
        if not isinstance(z, list) or len(z) != 2 or num(z[0], where) > num(z[1], where):
            raise BadPlan(f"{where}: zone must be [low, high]")
        num(r.setdefault("reclaim", z[1] if k == "hold" else z[0]), f"{where}: reclaim")
    if "min_volume" in r:
        num(r["min_volume"], f"{where}: min_volume")
    n = r.setdefault("closes", 1)
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise BadPlan(f"{where}: closes must be a whole number, 1 or more")
    return r


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---(\n|$)", text, re.S)
    if not m:
        raise BadPlan("no frontmatter")
    f, lists, cur = {}, {"x-trade-triggers": [], "x-trade-invalidation": []}, None
    for line in m[1].split("\n"):
        item = re.match(r"\s+-\s+(\{.*\})\s*$", line)
        if item and cur in lists:
            lists[cur].append(rule(item[1], f"{cur} #{len(lists[cur]) + 1}"))
        elif kv := re.match(r"([A-Za-z_][\w-]*):\s*(.*)$", line):
            cur = kv[1]
            f[cur] = kv[2].strip().strip("\"'")
        elif cur in lists and line.strip():
            raise BadPlan(f"{cur}: each rule goes on one line as `  - {{...}}`")
    p = {"path": path, "text": text, "ticker": f.get("ticker", "").upper(), "title": f.get("title", ""),
         "state": f.get("x-trade-status"), "triggers": lists["x-trade-triggers"], "stops": lists["x-trade-invalidation"]}
    if not re.fullmatch(r"[A-Z][A-Z0-9.\-]{0,9}", p["ticker"]):
        raise BadPlan("`ticker` is missing or not a symbol")
    if p["state"] not in STATES:
        raise BadPlan(f"x-trade-status must be one of {', '.join(STATES)}")
    if not p["triggers"]:
        raise BadPlan("no x-trade-triggers")
    try:
        p["lapses"] = dt.date.fromisoformat(f.get("x-trade-lapses", ""))
        p["since"] = dt.datetime.fromisoformat(f.get("x-trade-read-at", "").replace("Z", "+00:00"))
        if p["since"].tzinfo is None:
            raise ValueError
    except ValueError:
        raise BadPlan("x-trade-lapses needs YYYY-MM-DD and x-trade-read-at needs a time with a UTC offset")
    return p


def fired(r, bars, touch_from=0):
    """Index of the first bar on which the rule is met, or None. `manual` rules are never met by the script."""
    k, run, touched = r["when"], 0, False
    if k == "manual":
        return None
    for i, b in enumerate(bars):
        if k == "close_above":
            ok = b["close"] > r["level"]
        elif k == "close_below":
            ok = b["close"] < r["level"]
        else:  # hold: dip into the zone, then close above reclaim. reject: rally into it, then close below reclaim.
            lo, hi = r["zone"]
            up = k == "hold"
            touched = touched or i >= touch_from and (b["low"] <= hi if up else b["high"] >= lo)
            if b["close"] < lo if up else b["close"] > hi:
                touched = False
            ok = touched and (b["close"] > r["reclaim"] if up else b["close"] < r["reclaim"])
        ok = ok and b.get("volume", 0) >= r.get("min_volume", 0)
        run = run + 1 if ok else 0
        if run >= r["closes"]:
            return i
    return None


def completed(bars, now):
    """Drop a session that has not closed yet (16:15 ET leaves room for the closing print)."""
    n = now.astimezone(ET)
    last = n.date() if n.time() >= dt.time(16, 15) else n.date() - dt.timedelta(days=1)
    return [b for b in sorted(bars, key=lambda b: b["date"]) if dt.date.fromisoformat(b["date"]) <= last]


def judge(p, bars, now):
    """Return (state, event date, what happened). Events count from the first close after the read."""
    since = p["since"].astimezone(ET)
    first = since.date() if since.time() < dt.time(16, 0) else since.date() + dt.timedelta(days=1)
    seen = [b for b in completed(bars, now) if dt.date.fromisoformat(b["date"]) >= first]
    live = [b for b in seen if dt.date.fromisoformat(b["date"]) <= p["lapses"]]
    if p["state"] not in OPEN:
        return p["state"], None, ""
    # A dip earlier in the session the plan was written in is not a retest, so that bar cannot be the touch.
    skip = seen[:1] and seen[0]["date"] == since.date().isoformat() and since.time() >= dt.time(9, 30)
    first_hit = lambda rules, bs: min(((i, r) for r in rules if (i := fired(r, bs, int(bool(skip)))) is not None),
                                      key=lambda x: x[0], default=None)
    trig = first_hit(p["triggers"], live)
    stop = first_hit(p["stops"], seen if trig or p["state"] == "triggered" else live)
    if stop:
        i, r = stop
        return "invalidated", seen[i]["date"], f"{r['name']}: close {seen[i]['close']:g}"
    if trig:
        i, r = trig
        return "triggered", live[i]["date"], f"{r['name']}: close {live[i]['close']:g}"
    if p["state"] == "triggered":
        return "triggered", None, "recorded earlier"
    today = now.astimezone(ET)
    if today.date() > p["lapses"] or (today.date() == p["lapses"] and today.time() >= dt.time(16, 15)):
        return "lapsed", p["lapses"].isoformat(), "no trigger before the lapse date"
    return "waiting", None, ""


def describe(r):
    k = r["when"]
    s = {"close_above": lambda: f"close > {r['level']:g}", "close_below": lambda: f"close < {r['level']:g}",
         "hold": lambda: f"hold {r['zone'][0]:g}–{r['zone'][1]:g}, close > {r['reclaim']:g}",
         "reject": lambda: f"reject {r['zone'][0]:g}–{r['zone'][1]:g}, close < {r['reclaim']:g}",
         "manual": lambda: f"BY HAND: {r['text']}"}[k]()
    if r.get("min_volume"):
        s += f" on ≥ {r['min_volume'] / 1e6:g}M shares"
    if r["closes"] > 1:
        s += f", {r['closes']} closes in a row"
    return s


def distance(r, px):
    if r["when"] == "manual" or not px:
        return ""
    if "level" in r:
        return f" ({(r['level'] / px - 1) * 100:+.1f}%)"
    lo, hi = r["zone"]
    return " (in zone)" if lo <= px <= hi else f" ({((hi if px > hi else lo) / px - 1) * 100:+.1f}%)"


def record(p, state, day, what):
    head, body = re.match(r"(---\n.*?\n---)(.*)", p["text"], re.S).groups()
    head = re.sub(r"(?m)^x-trade-status:.*$", f"x-trade-status: {state}", head, count=1)
    line = f"- {day}: {state}. {what} (plans.py)\n"
    if re.search(r"(?m)^## History[ \t]*$", body):
        body = re.sub(r"(?m)^## History[ \t]*\n+", lambda m: "## History\n\n" + line, body, count=1)
    else:
        body = body.rstrip("\n") + "\n\n## History\n\n" + line
    p["path"].write_text(head + body, encoding="utf-8")


def fetch(ticker, key):
    rows = uw.get(f"stock/{ticker}/ohlc/1d?limit=500", key)["data"]
    reg = [r for r in rows if r.get("market_time") == "r"]
    return [{"date": r["date"], **{k: float(r[k]) for k in ("open", "high", "low", "close")},
             "volume": float(r.get("volume") or 0)} for r in reg]


def plans_dir(arg):
    if arg:
        return pathlib.Path(arg).expanduser()
    for k in [*uw._knowledge_dirs(), pathlib.Path("knowledge")]:
        if k.is_dir():
            return k / "plans"
    sys.exit("NO KNOWLEDGE DIR: run /trade setup first, or pass --dir.")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("tickers", nargs="*")
    for flag in ("--write", "--all"):
        a.add_argument(flag, action="store_true")
    for opt in ("--bars", "--dir", "--now"):
        a.add_argument(opt)
    a = a.parse_args()
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    folder, want = plans_dir(a.dir), {t.upper() for t in a.tickers}
    plans, bad = [], []
    for f in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        if f.name.startswith("_") or f.name in ("README.md", "index.md") or want and f.stem.upper() not in want:
            continue
        try:
            plans.append(load(f))
        except BadPlan as e:
            bad.append(f"BAD PLAN {f}: {e}")
    todo = [p for p in plans if p["state"] in OPEN]
    bars, errors = {}, {}
    if a.bars:
        bars = json.loads(pathlib.Path(a.bars).read_text())
    elif todo:
        key = uw.api_key("daily bars; or pass bars from another source with --bars")
        names = sorted({p["ticker"] for p in todo})

        def one(t):
            try:
                return t, fetch(t, key), None
            except SystemExit as e:
                return t, None, str(e)
            except Exception as e:  # one bad symbol must not hide the other plans
                return t, None, f"{type(e).__name__}: {e}"
        with cf.ThreadPoolExecutor(4) as ex:
            for t, b, err in ex.map(one, names):
                bars[t] = b or []
                if err or not b:
                    errors[t] = err or "no bars returned"
    n = now.astimezone(ET)
    print(f"Plans in {folder} · checked {n:%Y-%m-%d %H:%M} ET · completed regular sessions only\n")
    rows = []
    for p in plans:
        if p["state"] not in OPEN and not a.all and not want:
            continue
        b = bars.get(p["ticker"]) or []
        done = completed(b, now)
        if p["state"] in OPEN and not done:
            rows.append((0, f"| {p['ticker']} | NOT CHECKED | {errors.get(p['ticker'], 'no bars supplied')} | | | {p['lapses']} |"))
            continue
        state, day, what = judge(p, b, now)
        if a.write and state != p["state"]:
            record(p, state, day, what)
        px = done[-1]["close"] if done and p["state"] in OPEN else None
        last = f"{px:g} ({done[-1]['date'][5:]})" if px else ""
        new = "NEW " if state != p["state"] else ""
        show = lambda rs: "<br>".join(f"{r['name']}: {describe(r)}{distance(r, px)}" for r in rs)
        order = {"triggered": 1, "invalidated": 2, "lapsed": 3, "waiting": 4}.get(state, 5) + (0 if new else 4)
        rows.append((order, f"| {p['ticker']} | {new}{state}{f' {day}: {what}' if day else ''} | {last} | {show(p['triggers'])} | {show(p['stops'])} | {p['lapses']} |"))
    if rows:
        print("| Ticker | State | Last close | Triggers (distance from last close) | Invalidation | Lapses |\n|---|---|---|---|---|---|")
        print("\n".join(r for _, r in sorted(rows)))
    elif not bad:
        print("No plans." if not plans else "No open plans.")
    if bad:
        print("\n" + "\n".join(bad))
        sys.exit(2)


if __name__ == "__main__":
    main()
