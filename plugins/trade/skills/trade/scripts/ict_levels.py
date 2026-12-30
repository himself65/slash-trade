#!/usr/bin/env python3
"""Current ICT level map for index and commodity futures, from Unusual Whales futures candles.

    python3 ict_levels.py [ROOT ...] [--out DIR]        # default roots: ES NQ GC CL

Prints a markdown level map per instrument and writes three files to --out:
  ict-levels.html   chart per instrument (price path, session bands, level lines)
  ict-levels.pine   one TradingView indicator that draws the levels of whichever root the chart shows
  ict-levels.json   the same levels as data

Definitions follow references/ict-framework.md §2. Times are New York. A trading day runs 18:00 -> 17:00.
Pure standard library. Read-only: every request is a GET.
"""
import argparse, datetime as dt, html, json, os, pathlib, re, subprocess, sys, tempfile, urllib.error, urllib.request
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
API = "https://api.unusualwhales.com/api/"
DEFAULT_ROOTS = ["ES", "NQ", "GC", "CL"]
MICRO = {"MES": "ES", "MNQ": "NQ", "MGC": "GC", "MCL": "CL", "M2K": "RTY", "MYM": "YM"}
SESSIONS = [("Asia", 20 * 60, 24 * 60), ("London", 2 * 60, 5 * 60), ("NY AM", 9 * 60 + 30, 11 * 60), ("NY PM", 13 * 60 + 30, 16 * 60)]
FVG_MIN_ATR = 0.25          # same floor as the framework's test
EQUAL_TOL_ATR = 0.04        # swing points closer than this fraction of daily ATR count as "equal"


# ---------- access ----------
def _env_file_key(path):
    try:
        for line in pathlib.Path(path).read_text().splitlines():
            if line.startswith("UNUSUAL_WHALES_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")
    except OSError:
        pass
    return None


def _knowledge_dirs():
    if os.environ.get("TRADE_KNOWLEDGE_DIR"):
        yield pathlib.Path(os.environ["TRADE_KNOWLEDGE_DIR"]).expanduser()
    home = pathlib.Path.home()
    for f in ("AGENTS.md", "CLAUDE.md", home / ".codex/AGENTS.md", home / ".claude/CLAUDE.md"):
        try:
            m = re.search(r"^knowledge_path:\s*(\S+)", pathlib.Path(f).read_text(), re.M)
        except OSError:
            continue
        if m:
            yield pathlib.Path(m.group(1)).expanduser()


def api_key(need="futures candles; see references/commands/levels.md for the fallback"):
    """Resolution order of references/unusual-whales.md §1: env, repo-root .env (worktree-aware), knowledge dir."""
    if os.environ.get("UNUSUAL_WHALES_API_KEY"):
        return os.environ["UNUSUAL_WHALES_API_KEY"]
    cwd = pathlib.Path.cwd()
    roots = [cwd, *cwd.parents]
    try:
        common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, timeout=5)
        if common.returncode == 0:
            roots.insert(0, pathlib.Path(common.stdout.strip()).parent)
    except (OSError, subprocess.SubprocessError):
        pass
    cands = [r / n for r in roots[:6] for n in (".env", ".env.local")]
    for k in _knowledge_dirs():
        cands += [d / n for d in (k, k.parent) for n in (".env", ".env.local")]
    for c in cands:
        key = _env_file_key(c)
        if key:
            return key
    sys.exit("UNAVAILABLE: no UNUSUAL_WHALES_API_KEY found (env, repo .env or .env.local, knowledge dir). "
             f"This command needs Unusual Whales {need}.")


def get(path, key):
    req = urllib.request.Request(API + path, headers={
        "Authorization": f"Bearer {key}", "UW-CLIENT-API-ID": "100001",
        "Accept": "application/json", "User-Agent": "curl/8.7.1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf-8", "replace")
        if e.code in (401, 402, 403):
            sys.exit(f"UNAVAILABLE: HTTP {e.code} on /api/{path.split('?')[0]} — this data is not on this plan "
                     f"(futures candles need the Advanced tier or the futures add-on). Body: {body}")
        sys.exit(f"ERROR: HTTP {e.code} on /api/{path}: {body}")
    except urllib.error.URLError as e:
        sys.exit(f"UNAVAILABLE: no network connection to api.unusualwhales.com ({e.reason}). "
                 "The key and plan were not checked. In a sandboxed shell, rerun with network access approved.")


def bars(path, key):
    out = []
    for r in get(path, key).get("data", []):
        t = dt.datetime.fromisoformat(r["start"].replace("Z", "+00:00")).astimezone(NY)
        out.append({"t": t, "day": r["date"], "o": float(r["o"]), "h": float(r["h"]), "l": float(r["l"]), "c": float(r["c"])})
    out.sort(key=lambda b: b["t"])
    return out


# ---------- helpers ----------
def mins(t):
    return t.hour * 60 + t.minute


def in_window(b, a, z):
    return a <= mins(b["t"]) < z


def hl(bs):
    return (max(b["h"] for b in bs), min(b["l"] for b in bs)) if bs else (None, None)


def atr(bs, n=14):
    tr = [max(b["h"] - b["l"], abs(b["h"] - p["c"]), abs(b["l"] - p["c"])) for p, b in zip(bs, bs[1:])]
    return sum(tr[-n:]) / len(tr[-n:]) if tr else 0.0


def hourly(bs):
    out = []
    for b in bs:
        k = b["t"].replace(minute=0)
        if out and out[-1]["t"] == k:
            o = out[-1]; o["h"] = max(o["h"], b["h"]); o["l"] = min(o["l"], b["l"]); o["c"] = b["c"]; o["end"] = b["t"]
        else:
            out.append({"t": k, "end": b["t"], "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"], "day": b["day"]})
    return out


def status(kind, price, later, last):
    """ICT framework R2: a level is only 'swept' after a close back inside; until then it is a break."""
    if not later:
        return "untaken"
    if kind == "high":
        if max(b["h"] for b in later) <= price:
            return "untaken"
        return "raided, closed back below" if last < price else "broken, trading above"
    if min(b["l"] for b in later) >= price:
        return "untaken"
    return "raided, closed back above" if last > price else "broken, trading below"


def fvgs(bs, min_size, later_fn, tf):
    """Three-bar gaps with the part still unfilled. later_fn(i) -> bars after the third candle."""
    out = []
    for i in range(1, len(bs) - 1):
        a, c = bs[i - 1], bs[i + 1]
        for bull in (True, False):
            bot, top = (a["h"], c["l"]) if bull else (c["h"], a["l"])
            if top - bot < min_size:
                continue
            later = later_fn(i + 1)
            if bull:
                reach = min([b["l"] for b in later], default=top)
                if reach <= bot:
                    continue
                rem = (bot, min(top, reach))
            else:
                reach = max([b["h"] for b in later], default=bot)
                if reach >= top:
                    continue
                rem = (max(bot, reach), top)
            if rem[1] - rem[0] < 0.25 * min_size:               # a sliver left is not a zone
                continue
            out.append({"tf": tf, "side": "bull" if bull else "bear", "bot": rem[0], "top": rem[1], "orig": (bot, top),
                        "formed": bs[i]["day"] if tf == "1d" else f'{bs[i]["t"]:%m/%d %H:%M}',
                        "state": "untested" if rem == (bot, top) else "partly filled"})
    return out


# ---------- one instrument ----------
def build(root, key):
    cs = [c for c in get(f"futures/contracts?q={root}&days=3", key).get("data", [])
          if c.get("product") == root and not c.get("is_spread")]
    if not cs:
        return {"root": root, "error": f"no active {root} contract returned"}
    front = max(cs, key=lambda c: c.get("volume") or 0)
    name, tick = front["name"], float(front.get("tick_size") or 0.25)
    dec = max(0, len(f"{tick:.10f}".rstrip("0").split(".")[1])) if tick < 1 else 0
    m5 = bars(f"futures/{name}/candles?interval=5m&range=1m", key)
    d1 = bars(f"futures/{name}/candles?interval=1d&range=6m", key)
    if len(m5) < 300 or len(d1) < 5:
        return {"root": root, "contract": name, "error": "not enough bars returned"}
    last, now = m5[-1]["c"], m5[-1]["t"]
    days = sorted({b["day"] for b in m5})
    today, prev = days[-1], days[-2]
    T = [b for b in m5 if b["day"] == today]
    P = [b for b in m5 if b["day"] == prev]
    d_done = [b for b in d1 if b["day"] < today]
    A = atr(d_done)
    h1 = hourly(m5)
    A1 = atr(h1)
    after = lambda t: [b for b in m5 if b["t"] > t]
    L = []                                                   # levels: kind high|low|open, price, label, weight, status

    def add(kind, price, label, w, since=None, st=None):
        if price is None:
            return
        for x in L:                                          # merge labels that share a price
            if x["kind"] == kind and abs(x["price"] - price) < tick / 2:
                x["label"] += " · " + label; x["w"] = max(x["w"], w); return
        L.append({"kind": kind, "price": price, "label": label, "w": w,
                  "status": st if st else (status(kind, price, after(since), last) if since and kind != "open" else "")})

    # prior day (full session) and prior NY session
    ph, pl = hl(P); pend = P[-1]["t"]
    add("high", ph, "PDH", 3, pend); add("low", pl, "PDL", 3, pend)
    pny = [b for b in P if in_window(b, 570, 960)]
    if pny:
        nh, nl = hl(pny)
        add("high", nh, "prior NY-session high", 2, pny[-1]["t"]); add("low", nl, "prior NY-session low", 2, pny[-1]["t"])
    # weeks
    wk = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    weeks = sorted({wk(d) for d in days})
    if len(weeks) >= 2:
        W = [b for b in m5 if wk(b["day"]) == weeks[-2]]
        wh, wl = hl(W)
        add("high", wh, "prior-week high", 3, W[-1]["t"]); add("low", wl, "prior-week low", 3, W[-1]["t"])
    CW = [b for b in m5 if wk(b["day"]) == weeks[-1]]
    # lookbacks on completed daily bars
    for n in (20, 40, 60):
        w = d_done[-n:]
        if len(w) == n:
            add("high", max(b["h"] for b in w), f"{n}d high", 2, P[-1]["t"]); add("low", min(b["l"] for b in w), f"{n}d low", 2, P[-1]["t"])
    # today's completed sessions, and the overnight range once New York is open
    for nm, a, z in SESSIONS:
        s = [b for b in T if in_window(b, a, z)]
        if s and not in_window(m5[-1], a, z):                # skip a session that is still forming
            sh, sl = hl(s)
            add("high", sh, f"{nm} high", 2, s[-1]["t"]); add("low", sl, f"{nm} low", 2, s[-1]["t"])
    on = [b for b in T if mins(b["t"]) >= 1080 or mins(b["t"]) < 570]
    if on and any(in_window(b, 570, 1020) for b in T):
        oh, ol = hl(on)
        add("high", oh, "overnight high", 2, on[-1]["t"]); add("low", ol, "overnight low", 2, on[-1]["t"])
    th, tl = hl(T)
    add("high", th, "today's high", 1, st="live"); add("low", tl, "today's low", 1, st="live")
    # unswept 1h swing points, clustered into equal highs / lows
    for kind, key_ in (("high", "h"), ("low", "l")):
        sw = []
        for i in range(2, len(h1) - 2):
            v = h1[i][key_]; nb = [h1[j][key_] for j in (i - 2, i - 1, i + 1, i + 2)]
            if (v > max(nb)) if kind == "high" else (v < min(nb)):
                if status(kind, v, after(h1[i]["end"]), last) == "untaken" and abs(v - last) < 3 * A:
                    sw.append((v, h1[i]["t"]))
        sw.sort()
        groups = []
        for v, t in sw:
            if groups and v - groups[-1][-1][0] <= EQUAL_TOL_ATR * A:
                groups[-1].append((v, t))
            else:
                groups.append([(v, t)])
        for g in groups:
            px = max(v for v, _ in g) if kind == "high" else min(v for v, _ in g)
            when = max(t for _, t in g).strftime("%m/%d %H:%M")
            add(kind, px, (f"equal {kind}s ×{len(g)}" if len(g) > 1 else f"1h swing {kind}") + f" ({when})", 2 if len(g) > 1 else 1, st="untaken")
    # reference opens
    def first_at(m):
        return next((b for b in T if mins(b["t"]) == m), None)
    add("open", T[0]["o"], "18:00 open", 1)
    for m, nm in ((0, "midnight open"), (510, "08:30 open"), (570, "09:30 open")):
        b = first_at(m)
        if b:
            add("open", b["o"], nm, 1)
    if CW:
        add("open", CW[0]["o"], "week open", 1)
    # zones
    Z = []
    Z += fvgs(d_done[-60:], FVG_MIN_ATR * A, lambda j, s=d_done[-60:]: s[j + 1:] + T, "1d")
    hsrc = [b for b in h1 if b["end"] < now.replace(minute=0)]            # completed hours only
    Z += fvgs(hsrc[-120:], FVG_MIN_ATR * A1, lambda j, s=hsrc[-120:]: after(s[j]["end"]), "1h")
    for z in Z:
        z["rel"] = "above" if z["bot"] > last else "below" if z["top"] < last else "inside"
        z["dist"] = 0 if z["rel"] == "inside" else min(abs(z["bot"] - last), abs(z["top"] - last))
    keep = []
    for tf in ("1d", "1h"):
        for rel in ("above", "inside", "below"):
            keep += sorted([z for z in Z if z["tf"] == tf and z["rel"] == rel], key=lambda z: z["dist"])[:2]
    gaps = []
    if abs(T[0]["o"] - P[-1]["c"]) >= 0.02 * A:
        gaps.append({"name": "NDOG", "bot": min(T[0]["o"], P[-1]["c"]), "top": max(T[0]["o"], P[-1]["c"])})
    if len(weeks) >= 2 and abs(CW[0]["o"] - W[-1]["c"]) >= 0.02 * A:
        gaps.append({"name": "NWOG", "bot": min(CW[0]["o"], W[-1]["c"]), "top": max(CW[0]["o"], W[-1]["c"])})
    # dealing range: 20 sessions including today
    w20 = d1[-20:]
    rh, rl = max(b["h"] for b in w20), min(b["l"] for b in w20)
    pos = (last - rl) / (rh - rl) if rh > rl else 0.5
    m = mins(now)
    clock = next((nm for nm, a, z in SESSIONS if a <= m < z), None) or (
        "NY lunch" if 660 <= m < 810 else "pre-NY" if 300 <= m < 570 else "close / settlement" if 960 <= m < 1080 else "between sessions")
    exp = front.get("expiry")
    roll = bool(exp) and (dt.date.fromisoformat(exp) - now.date()).days <= 5
    return {"root": root, "contract": name, "expiry": exp, "roll_soon": roll, "tick": tick, "dec": dec, "last": last,
            "asof": now, "atr": A, "atr1h": A1, "clock": clock, "levels": L, "zones": keep, "gaps": gaps,
            "range": {"high": rh, "low": rl, "eq": (rh + rl) / 2, "pos": pos}, "plot": P + T, "today": today, "prev": prev}


# ---------- output ----------
def fmt(x, d):
    return f"{x:,.{d}f}"


def markdown(r):
    if r.get("error"):
        return f"## {r['root']}\n{r['error']}\n"
    d = r["dec"]; last = r["last"]
    o = [f"## {r['root']} ({r['contract']}, exp {r['expiry']}{' — ROLL WITHIN 5 DAYS' if r['roll_soon'] else ''})",
         f"Last {fmt(last, d)} in the 5m bar that opened {r['asof']:%m/%d %H:%M} ET · session: {r['clock']} · daily ATR(14) {fmt(r['atr'], d)}",
         "Highs are buy-side liquidity, lows are sell-side. Status follows the reclaim-close rule: a level is 'raided' only after price closed back through it."]
    for title, cond, rev in (("Above price", lambda x: x["price"] > last, False), ("Below price", lambda x: x["price"] <= last, True)):
        o.append(f"\n**{title}**\n\n| Level | What | Status | Away |\n|---|---|---|---|")
        rows = sorted([x for x in r["levels"] if x["kind"] != "open" and cond(x)], key=lambda x: x["price"], reverse=rev)
        for x in rows[:12]:
            o.append(f"| {fmt(x['price'], d)} | {x['label']} | {x['status']} | {abs(x['price'] - last) / r['atr']:.2f} ATR |")
    o.append("\n**Zones**\n\n| Zone | What | State |\n|---|---|---|")
    for z in sorted(r["zones"], key=lambda z: -z["top"]):
        o.append(f"| {fmt(z['bot'], d)}–{fmt(z['top'], d)} | {z['tf']} {z['side']}ish FVG, formed {z['formed']} ({z['rel']} price) | {z['state']} |")
    for g in r["gaps"]:
        o.append(f"| {fmt(g['bot'], d)}–{fmt(g['top'], d)} | {g['name']} (opening gap) | reference |")
    o.append("\n**Opens:** " + " · ".join(f"{x['label']} {fmt(x['price'], d)}" for x in r["levels"] if x["kind"] == "open"))
    rg = r["range"]
    o.append(f"**Dealing range (20 sessions):** {fmt(rg['low'], d)} – {fmt(rg['high'], d)}, equilibrium {fmt(rg['eq'], d)}; "
             f"price at {rg['pos'] * 100:.0f}% → {'premium' if rg['pos'] > 0.5 else 'discount'}\n")
    return "\n".join(o)


CSS = """
:root{--bg:#fff;--fg:#1b1f24;--mut:#6b7280;--grid:#e5e7eb;--px:#1f2937;--hi:#c2410c;--lo:#15803d;--op:#64748b;--bull:#16a34a;--bear:#dc2626;--band:#94a3b8}
@media (prefers-color-scheme: dark){:root{--bg:#0f1115;--fg:#e5e7eb;--mut:#9ca3af;--grid:#262b33;--px:#e5e7eb;--hi:#fb923c;--lo:#4ade80;--op:#94a3b8;--bull:#22c55e;--bear:#f87171;--band:#64748b}}
body{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:13px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
h1{font-size:16px;margin:0 0 2px}.sub{color:var(--mut);margin:0 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,560px),1fr));gap:14px}
.card{border:1px solid var(--grid);border-radius:8px;padding:10px 10px 6px}.card h2{font-size:14px;margin:0}.card p{margin:0 0 4px;color:var(--mut);font-size:12px}
svg{width:100%;height:auto;display:block}text{font:10px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:var(--mut)}
.px{fill:none;stroke:var(--px);stroke-width:1.2}.hi{stroke:var(--hi)}.lo{stroke:var(--lo)}.op{stroke:var(--op)}
.thi{fill:var(--hi)}.tlo{fill:var(--lo)}.top_{fill:var(--op)}.band{fill:var(--band);opacity:.10}.sep{stroke:var(--grid)}
.zb{fill:var(--bull);opacity:.13}.zr{fill:var(--bear);opacity:.13}.legend{color:var(--mut);font-size:12px;margin-top:10px}
"""


def short(label):
    parts = label.split(" · ")
    named = [p for p in parts if not p.startswith("1h swing")] or parts
    return " · ".join(named[:2])


def svg(r):
    Wd, Ht, ml, mr, mt, mb = 660, 400, 6, 215, 18, 18
    P = r["plot"]; d = r["dec"]; last = r["last"]
    lo = min(b["l"] for b in P) - 0.3 * r["atr"]; hi = max(b["h"] for b in P) + 0.3 * r["atr"]
    pw, ph = Wd - ml - mr, Ht - mt - mb
    X = lambda i: ml + pw * i / max(1, len(P) - 1)
    Y = lambda p: mt + ph * (hi - p) / (hi - lo)
    s = [f'<svg viewBox="0 0 {Wd} {Ht}" role="img" aria-label="{r["root"]} ICT levels">']
    for nm, a, z in SESSIONS:                                 # session bands
        idx = [i for i, b in enumerate(P) if in_window(b, a, z)]
        run = []
        for i in idx:
            if run and i == run[-1][-1] + 1:
                run[-1].append(i)
            else:
                run.append([i])
        for g in run:
            s.append(f'<rect class="band" x="{X(g[0]):.1f}" y="{mt}" width="{max(1, X(g[-1]) - X(g[0])):.1f}" height="{ph}"/>')
            s.append(f'<text x="{(X(g[0]) + X(g[-1])) / 2:.1f}" y="{mt - 4}" text-anchor="middle">{nm}</text>')
    for i, b in enumerate(P):                                 # day separator and clock ticks
        m = mins(b["t"])
        if m == 1080:
            s.append(f'<line class="sep" x1="{X(i):.1f}" y1="{mt}" x2="{X(i):.1f}" y2="{mt + ph}"/>')
        if m in (1080, 0, 570):
            s.append(f'<text x="{X(i):.1f}" y="{Ht - 5}" text-anchor="{"start" if i == 0 else "middle"}">{b["t"]:%m/%d}</text>'
                     if m == 1080 else f'<text x="{X(i):.1f}" y="{Ht - 5}" text-anchor="middle">{b["t"]:%H:%M}</text>')
    for z in r["zones"]:
        if z["top"] > lo and z["bot"] < hi:
            y1, y2 = Y(min(z["top"], hi)), Y(max(z["bot"], lo))
            s.append(f'<rect class="{"zb" if z["side"] == "bull" else "zr"}" x="{ml}" y="{y1:.1f}" width="{pw}" height="{max(1.5, y2 - y1):.1f}"/>')
            s.append(f'<text x="{ml + pw - 3}" y="{y1 + 9:.1f}" text-anchor="end">{z["tf"]} {z["side"]} FVG</text>')
    s.append('<polyline class="px" points="' + " ".join(f"{X(i):.1f},{Y(b['c']):.1f}" for i, b in enumerate(P)) + '"/>')
    vis = sorted([x for x in r["levels"] if lo < x["price"] < hi], key=lambda x: -x["price"])
    ys = []
    for x in vis:                                             # push labels apart
        y = Y(x["price"])
        if ys and y - ys[-1] < 11:
            y = ys[-1] + 11
        ys.append(y)
    for x, ly in zip(vis, ys):
        y = Y(x["price"]); k = {"high": "hi", "low": "lo", "open": "op"}[x["kind"]]
        dash = ' stroke-dasharray="2 3"' if x["kind"] == "open" or x["status"] == "live" else (' stroke-dasharray="6 3"' if x["w"] < 3 else "")
        s.append(f'<line class="{k}" x1="{ml}" y1="{y:.1f}" x2="{ml + pw}" y2="{y:.1f}" stroke-width="{1.6 if x["w"] >= 3 else 0.9}"{dash}/>')
        s.append(f'<line class="{k}" x1="{ml + pw}" y1="{y:.1f}" x2="{ml + pw + 6}" y2="{ly:.1f}" stroke-width=".6"/>')
        lab = html.escape(f"{fmt(x['price'], d)} {short(x['label'])}")
        s.append(f'<text class="t{k if k != "op" else "op_"}" x="{ml + pw + 8}" y="{ly + 3:.1f}">{lab}</text>')
    s.append(f'<circle cx="{X(len(P) - 1):.1f}" cy="{Y(last):.1f}" r="2.5" fill="var(--px)"/></svg>')
    return "".join(s)


def page(res):
    ok = [r for r in res if not r.get("error")]
    asof = max(r["asof"] for r in ok)
    cards = []
    for r in ok:
        rg = r["range"]
        cards.append(f'<div class="card"><h2>{r["root"]} · {fmt(r["last"], r["dec"])}</h2><p>{r["contract"]} · {r["clock"]} · ATR {fmt(r["atr"], r["dec"])} · '
                     f'20-session range at {rg["pos"] * 100:.0f}% ({"premium" if rg["pos"] > .5 else "discount"})</p>{svg(r)}</div>')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>ICT levels</title><style>{CSS}</style></head><body><h1>ICT level map</h1>'
            f'<p class="sub">Latest 5-minute bar opened {asof:%Y-%m-%d %H:%M} ET · prior and current trading day (18:00 → 17:00) · location and timing only, not direction</p>'
            f'<div class="grid">{"".join(cards)}</div><p class="legend">Orange = highs (buy-side liquidity) · green = lows (sell-side) · grey dotted = opens · '
            f'thick = prior-day / prior-week extremes · shaded rows = unfilled fair value gaps · shaded columns = Asia, London, NY AM, NY PM</p></body></html>')


def pine(res):
    o = ['//@version=6', f'indicator("ICT levels {max(r["asof"] for r in res if not r.get("error")):%m/%d %H:%M} ET", overlay = true, max_lines_count = 100, max_labels_count = 100, max_boxes_count = 30)',
         'r0 = syminfo.root', 'root = ' + " : ".join(f'r0 == "{k}" ? "{v}"' for k, v in MICRO.items()) + ' : r0', '',
         'lvl(float p, string txt, color c, int w, string st) =>',
         '    line.new(bar_index, p, bar_index + 1, p, extend = extend.both, color = c, width = w, style = st)',
         '    label.new(bar_index + 6, p, txt, style = label.style_label_left, color = color.new(c, 100), textcolor = c, size = size.small)', '',
         'zone(float top, float bot, string txt, color c) =>',
         '    box.new(bar_index, top, bar_index + 1, bot, extend = extend.both, bgcolor = color.new(c, 90), border_color = color.new(c, 70), text = txt, text_color = color.new(c, 30), text_size = size.small, text_halign = text.align_right, text_valign = text.align_top)', '',
         'if barstate.islast', '    for ln in line.all', '        line.delete(ln)', '    for lb in label.all', '        label.delete(lb)',
         '    for bx in box.all', '        box.delete(bx)']
    for r in res:
        if r.get("error"):
            continue
        d = r["dec"]
        o.append(f'    if root == "{r["root"]}"')
        for x in sorted(r["levels"], key=lambda x: -x["price"]):
            if abs(x["price"] - r["last"]) > 4 * r["atr"]:
                continue
            col = {"high": "color.orange", "low": "color.green", "open": "color.gray"}[x["kind"]]
            st = "line.style_dotted" if x["kind"] == "open" or x["status"] == "live" else "line.style_solid" if x["w"] >= 3 else "line.style_dashed"
            txt = f'{fmt(x["price"], d)} {x["label"]}'.replace('"', "'")
            o.append(f'        lvl({x["price"]:.{d}f}, "{txt}", {col}, {2 if x["w"] >= 3 else 1}, {st})')
        for z in r["zones"]:
            o.append(f'        zone({z["top"]:.{d}f}, {z["bot"]:.{d}f}, "{z["tf"]} {z["side"]} FVG", {"color.green" if z["side"] == "bull" else "color.red"})')
    return "\n".join(o) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roots", nargs="*", default=DEFAULT_ROOTS, help="futures roots, e.g. ES NQ GC CL RTY YM SI HG NG ZN")
    ap.add_argument("--out", default=str(pathlib.Path(tempfile.gettempdir()) / "ict-levels"), help="directory for the html / pine / json files")
    a = ap.parse_args()
    key = api_key()
    res = [build(MICRO.get(r.upper(), r.upper()), key) for r in a.roots]
    print("\n".join(markdown(r) for r in res))
    if not any(not r.get("error") for r in res):
        sys.exit(1)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "ict-levels.html").write_text(page(res))
    (out / "ict-levels.pine").write_text(pine(res))
    slim = [{k: v for k, v in r.items() if k != "plot"} for r in res]
    (out / "ict-levels.json").write_text(json.dumps(slim, indent=1, default=str))
    print(f"Files: {out / 'ict-levels.html'} · {out / 'ict-levels.pine'} · {out / 'ict-levels.json'}")


if __name__ == "__main__":
    main()
