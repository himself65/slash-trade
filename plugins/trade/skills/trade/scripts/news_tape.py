#!/usr/bin/env python3
"""One-day price chart with the news written on it: which headline moved the tape, and which move had none.

    python3 news_tape.py DAY.json [--out FILE.svg] [--bars FILE.csv]

DAY.json, times in New York:
  {"ticker": "SPY", "date": "2026-12-29", "news": [
    {"t": "12:01", "short": "Headline in a few words", "move": ["11:59", "12:09"]},
    {"t": "09:14", "short": "Headline with no visible reaction", "note": "Your own second line"},
    {"t": "13:25", "t2": "13:44", "short": "No headline found"}]}
  t + move   the reaction window is highlighted and its size is computed from the bars
  t + t2     a grey band for a move without a catalyst
  optional   "title", "pre" (start of the dashed pre-market line, default 08:00), "close" (default 16:00)

The script does not fetch news. The headlines come from the reader's own feed.
Bars come from Unusual Whales one-minute candles, or from --bars, a CSV of HH:MM,price rows.
Pure standard library. Read-only: every request is a GET.
"""
import argparse, csv, datetime as dt, json, pathlib, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from html import escape

sys.dont_write_bytecode = True      # keep __pycache__ out of the installed skill
from ict_levels import API, NY, api_key  # noqa: E402

W, LEFT, RIGHT, PLOT, LANE, OPEN = 1080, 58, 16, 380, 40, 570
CSS = """svg{--bg:#fff;--ink:#1a1a1a;--sub:#666;--grid:#e7e7e7;--axis:#c2c2c2;--hl:#f2a600}
@media(prefers-color-scheme:dark){svg{--bg:#191919;--ink:#efefef;--sub:#a0a0a0;--grid:#303030;--axis:#474747;--hl:#d28e05}}
text{font:12px -apple-system,"Segoe UI",Roboto,"PingFang SC","Noto Sans CJK SC",sans-serif;fill:var(--sub)}.k{fill:var(--ink);font-weight:600}.h{fill:var(--ink);font-weight:600;font-size:18px}"""


def mins(s):
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(s)):
        sys.exit(f"ERROR: {s!r} is not a HH:MM time")
    return int(s[:2]) * 60 + int(s[3:])


def hm(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def width(s):
    return sum(12.5 if unicodedata.east_asian_width(c) in "WF" else 7 for c in s)


def uw_bars(ticker, date):
    key = api_key("one-minute candles, or pass --bars with a CSV of HH:MM,price rows")
    url = f"{API}stock/{urllib.parse.quote(ticker)}/ohlc/1m?" + urllib.parse.urlencode({"date": date, "limit": 2500})
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}", "UW-CLIENT-API-ID": "100001",
                                               "Accept": "application/json", "User-Agent": "curl/8.7.1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            rows = json.load(r).get("data", [])
    except urllib.error.HTTPError as e:
        sys.exit(f"ERROR: HTTP {e.code} on one-minute candles: {e.read()[:300].decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"UNAVAILABLE: no network connection to api.unusualwhales.com ({e.reason})")
    out = {}
    for r in rows:
        t = dt.datetime.fromisoformat(r["start_time"].replace("Z", "+00:00")).astimezone(NY)
        if t.date().isoformat() == date and r["market_time"] in ("pr", "r"):
            out[t.hour * 60 + t.minute] = float(r["close"])
    return out


def csv_bars(path):
    with open(path, newline="") as f:
        return {mins(r[0].strip()): float(r[1]) for r in csv.reader(f) if len(r) > 1 and r[0][:1].isdigit()}


def fill(bars, start, close):
    """One price per minute, carrying the last print forward over minutes without a trade."""
    have = [t for t in sorted(bars) if start <= t < close]
    if not any(t >= OPEN for t in have):
        sys.exit("ERROR: no regular-session bars for that date")
    if have[0] > start:
        start = have[0]
    out, last = [], bars[have[0]]
    for t in range(start, have[-1] + 1):
        last = bars.get(t, last)
        out.append(last)
    return start, out


def lanes(items):
    """Pick a row and a side for each label so that no label covers another label or its leader line."""
    def bad(p, q):
        if p["row"] == q["row"]:
            return p["a"] < q["b"] + 8 and q["a"] < p["b"] + 8
        high, low = (p, q) if p["row"] > q["row"] else (q, p)
        return low["a"] - 6 < high["x"] < low["b"] + 6

    def place(n, got):
        if len(got) == len(items):
            return got
        it = items[len(got)]
        for left in (False, True):
            a, b = (it["x"] - it["w"], it["x"]) if left else (it["x"], it["x"] + it["w"])
            if a < 0 or b > W - 4:
                continue
            for row in range(n):
                p = dict(it, left=left, a=a, b=b, row=row)
                if not any(bad(p, q) for q in got):
                    done = place(n, got + [p])
                    if done:
                        return done
        return None

    if not items:
        return 0, []
    for n in range(1, len(items) + 1):
        got = place(n, [])
        if got:
            return n, got
    print("WARNING: labels overlap; shorten the headlines or drop one", file=sys.stderr)
    n = len(items)
    return n, [dict(it, left=it["x"] + it["w"] > W - 4, row=n - 1 - i) for i, it in enumerate(items)]


def chart(cfg, bars):
    ticker, news = cfg["ticker"].upper(), sorted(cfg.get("news", []), key=lambda n: n["t"])
    start, px = fill(bars, mins(cfg.get("pre", "08:00")), mins(cfg.get("close", "16:00")))
    end = start + len(px)
    at = lambda t: px[min(max(t - start, 0), len(px) - 1)]
    x = lambda t: LEFT + (t - start) / (end - start) * (W - LEFT - RIGHT)
    items = []
    for n in news:
        t, t2 = mins(n["t"]), mins(n["t2"]) if n.get("t2") else None
        u, v = (mins(q) for q in n["move"]) if n.get("move") else (t, t2) if t2 else (None, None)
        if not start <= t < end or (u is not None and not start <= u < v < end):
            sys.exit(f"ERROR: {n['t']} {n['short']!r} is outside the bars ({hm(start)}-{hm(end - 1)}), or its window runs backwards")
        note = n.get("note") or ("" if u is None else f"{ticker} " + f"{(at(v) / at(u) - 1) * 100:+.2f}%".replace("-", "−") + f", {hm(u)}–{hm(v)}")
        head = f"{n['t']}{'–' + n['t2'] if t2 else ''} {n['short']}"
        cx, w = x((t + t2) / 2 if t2 else t), max(width(head) * 1.04, width(note)) + 10
        items.append(dict(x=cx, w=w, t=t, t2=t2, u=u, v=v, head=head, note=note))
    rows, items = lanes(items)
    top, lo, hi = 66 + rows * LANE + 14, min(px), max(px)
    step = next((s for s in (.05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200) if (hi - lo) / s <= 7), 500)
    lo, hi = int(lo / step) * step, (int(hi / step) + 1) * step
    y = lambda p: top + (hi - p) / (hi - lo) * PLOT
    height, s = top + PLOT + 48, []
    text = lambda a, b, q, o="": s.append(f'<text x="{a:.1f}" y="{b:.1f}" {o}>{escape(q)}</text>')
    line = lambda a, b, c, d, o: s.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" {o}/>')
    path = lambda a, b, o: s.append('<path d="' + "".join(f"{'L' if t > a else 'M'}{x(t):.1f} {y(at(t)):.1f}" for t in range(a, b + 1))
                                    + f'" fill="none" stroke-linejoin="round" stroke-linecap="round" {o}/>')
    text(LEFT, 26, cfg.get("title") or f"{ticker} on {cfg['date']}: price and headlines", 'class="h"')
    text(LEFT, 46, "One-minute closes, New York time. Dashed: pre-market. Yellow: move around a headline. Grey: move with no headline found.")
    for i in range(round((hi - lo) / step) + 1):
        p = lo + i * step
        line(LEFT, y(p), W - RIGHT, y(p), 'stroke="var(--grid)"')
        text(LEFT - 8, y(p) + 4, f"{p:.2f}" if step < 1 else f"{p:.0f}", 'text-anchor="end"')
    for n in items:
        if n["t2"]:
            s.append(f'<rect x="{x(n["t"]):.1f}" y="{top - 6}" width="{x(n["t2"]) - x(n["t"]):.1f}" height="{PLOT + 6}" fill="var(--sub)" opacity=".14"/>')
    if start < OPEN:
        line(x(OPEN), top - 6, x(OPEN), top + PLOT, 'stroke="var(--axis)"')
        text(x(OPEN) + 5, top + PLOT - 6, "09:30 open")
        path(start, OPEN, 'stroke="var(--ink)" stroke-width="1.4" stroke-dasharray="3 3"')
    for n in items:
        if n["u"] is not None and not n["t2"]:
            path(n["u"], n["v"], 'stroke="var(--hl)" stroke-width="8" opacity=".55"')
    path(max(start, OPEN), end - 1, 'stroke="var(--ink)" stroke-width="1.8"')
    for n in items:
        yy, c = 66 + (rows - 1 - n["row"]) * LANE + 12, "--sub" if n["t2"] else "--hl"
        line(n["x"], yy - 11, n["x"], top - 6 if n["t2"] else y(at(n["t"])), f'stroke="var({c})" stroke-width="1.3"')
        if not n["t2"]:
            s.append(f'<circle cx="{n["x"]:.1f}" cy="{y(at(n["t"])):.1f}" r="3.5" fill="var(--hl)"/>')
        a, o = (n["x"] - 6, ' text-anchor="end"') if n["left"] else (n["x"] + 6, "")
        text(a, yy, n["head"], 'class="k"' + o)
        text(a, yy + 16, n["note"], o)
    for t in range(-(-start // 30) * 30, end + 1, 30):
        text(x(t), top + PLOT + 18, hm(t), f'text-anchor="{"start" if t == start else "end" if t >= end - 1 else "middle"}"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" '
            f'aria-label="{escape(ticker)} {cfg["date"]} with {len(items)} marked events"><style>{CSS}</style>'
            f'<rect width="{W}" height="{height}" fill="var(--bg)"/>{"".join(s)}</svg>\n'), items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("day", help="JSON file with the ticker, the date and the headlines")
    ap.add_argument("--out", help="SVG to write (default: next to the JSON file)")
    ap.add_argument("--bars", help="CSV of HH:MM,price rows to use in place of Unusual Whales")
    a = ap.parse_args()
    cfg = json.loads(pathlib.Path(a.day).read_text(encoding="utf-8"))
    for k in ("ticker", "date"):
        if not cfg.get(k):
            sys.exit(f"ERROR: {a.day} has no {k!r}")
    svg, items = chart(cfg, csv_bars(a.bars) if a.bars else uw_bars(cfg["ticker"].upper(), cfg["date"]))
    out = pathlib.Path(a.out) if a.out else pathlib.Path(a.day).with_suffix(".svg")
    out.write_text(svg, encoding="utf-8")
    for n in items:
        print(f"{n['head']} | {n['note']}")
    print(out)


if __name__ == "__main__":
    main()
