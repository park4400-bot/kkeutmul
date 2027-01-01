"""Yearly season of each dessert from weekly Naver search trends -> data/season.json,
the average of the last ten years for every day of the year -> data/curve.json,
and the last three years of the desserts without a season -> data/trend.json.
data/lift.json says in which part of the year those are searched more than usual.

A year is cut at the dessert's quietest month and smoothed over 3 weeks. The
season is the stretch around the peak with at least half of the peak's searches.
Dates are stored as days from 1 January of the year the season starts in, as if
no year were a leap year, so a winter season can end after day 365.
"""
import datetime as dt
import json
import statistics as st
from pathlib import Path

from desserts import ALWAYS, EVERYDAY, SEASONAL, WAVES

ROOT = Path(__file__).resolve().parents[1]
TRENDS = ROOT.parent / "naver-trends"
RECENT = 5  # typical dates use the latest seasons; search habits changed since 2016
WEEK = dt.timedelta(days=7)


def raw(key):
    data = {dt.date.fromisoformat(d["period"]): d["ratio"] for d in json.loads((TRENDS / f"season.{key}.json").read_text(encoding="utf-8"))}
    day, rows = min(data), []
    while day <= max(data):  # weeks with too few searches are missing: count them as 0
        rows.append((day, data.get(day, 0)))
        day += WEEK
    return rows


def load(key):
    rows = raw(key)
    return [(rows[i][0], st.mean(v for _, v in rows[max(0, i - 1):i + 2])) for i in range(len(rows))]


def offset(day, year):
    day = day.replace(day=28) if (day.month, day.day) == (2, 29) else day
    return (day.replace(year=2026 + day.year - year) - dt.date(2026, 1, 1)).days


def seasons(key):
    weeks = load(key)
    month = {m: st.median(v for d, v in weeks if d.month == m) for m in range(1, 13)}
    low = min(month, key=month.get)
    found = []
    for year in range(2015, 2027):
        w = [x for x in weeks if dt.date(year, low, 1) <= x[0] < dt.date(year + 1, low, 1)]
        if len(w) < 20 or w[0][0] > dt.date(year, low, 1) + 2 * WEEK:  # the first year starts mid-season
            continue
        peak = max(range(len(w)), key=lambda i: w[i][1])
        a = z = peak
        while a and w[a - 1][1] >= w[peak][1] / 2:
            a -= 1
        while z < len(w) - 1 and w[z + 1][1] >= w[peak][1] / 2:
            z += 1
        if a == 0 or z > len(w) - 4:  # cut off by the edge of the data, or still going
            continue
        y = w[a][0].year
        end = w[z][0] + dt.timedelta(days=6)
        found.append([y, offset(w[a][0], y), offset(w[peak][0], y), offset(end, y), dt.date(year, low, 1)])
    usual = st.median(f[1] for f in found)
    for f in found:  # a winter that only took off in January still belongs to the year before
        if f[1] < usual - 182:
            f[:] = [f[0] - 1, *(d + 365 for d in f[1:4]), f[4]]
    middle = st.median(f[2] % 365 for f in found)
    away = lambda f: min(abs(f[2] % 365 - middle), 365 - abs(f[2] % 365 - middle))
    rows = [f for f in found if away(f) <= 75]
    years = {f[0] for f in rows}  # missing years: the peak was a one-off spike far from the usual season
    return [f[:4] for f in rows], [y for y in range(min(years), max(years)) if y not in years], [f[4] for f in rows]


def curve(key, cuts):
    """Average searches on each of 365 days. Every year counts the same: its own peak is 100 before averaging."""
    daily, rows = {}, raw(key)
    for (d0, v0), (_, v1) in zip(rows, rows[1:]):  # a week's value sits on its Thursday; straight lines between
        for n in range(7):
            daily[d0 + dt.timedelta(days=3 + n)] = v0 + (v1 - v0) * n / 7
    days = [[] for _ in range(365)]
    for cut in cuts[-10:]:
        year = [(d, v) for d, v in daily.items() if cut <= d < cut.replace(year=cut.year + 1) and (d.month, d.day) != (2, 29)]
        top = max(v for _, v in year)
        for d, v in year:
            days[offset(d, d.year)].append(v / top)
    mean = [st.mean(v) for v in days]
    return {"years": len(cuts[-10:]), "days": [round(100 * v / max(mean), 1) for v in mean]}


def trend(key):
    """The last 156 full weeks; the best of them is 100."""
    rows = raw(key)[:-1][-156:]  # the newest week may not be complete
    top = max(v for _, v in rows)
    return {"from": str(rows[0][0]), "weeks": [round(100 * v / top, 1) for _, v in rows]}


def lift(key):
    """Typical week of each season against the typical week of the same year, in the last five years from December to
    November. A season counts if it was at least 5% above in four of them; the value is the middle one, in percent."""
    found = {}
    last = max(d for d, _ in raw(key))
    final = last.year if last.month >= 12 else last.year - 1
    years = [[(d, v) for d, v in raw(key) if dt.date(y - 1, 12, 1) <= d < dt.date(y, 12, 1)] for y in range(final - 4, final + 1)]
    for n, name in enumerate(("겨울", "봄", "여름", "가을")):
        up = [st.median(v for d, v in y if d.month % 12 // 3 == n) / st.median(v for _, v in y) for y in years]
        if sum(u >= 1.05 for u in up) >= 4:
            found[name] = round(100 * st.median(up) - 100)
    return found


def main():
    (ROOT / "data/lift.json").write_text(json.dumps({k: lift(k) for k in (*ALWAYS, *EVERYDAY) if k not in WAVES}, ensure_ascii=False), encoding="utf-8")
    (ROOT / "data/trend.json").write_text(json.dumps({k: trend(k) for k in ALWAYS}), encoding="utf-8")
    out, curves = {}, {}
    for key, (_, name, _words) in SEASONAL.items():
        rows, odd, cuts = seasons(key)
        curves[key] = curve(key, cuts)
        new = list(zip(*rows[-RECENT:]))
        old = [r[3] for r in rows[:-RECENT]]
        out[key] = {"start": int(st.median(new[1])), "peak": int(st.median(new[2])), "end": int(st.median(new[3])),
                    "end_max": max(new[3]), "end_before": int(st.median(old)) if len(old) >= 3 else None, "odd": odd, "years": rows}
        f = lambda d: (dt.date(2026, 1, 1) + dt.timedelta(days=d)).strftime("%m/%d")
        print(name, f(out[key]["start"]), f(out[key]["peak"]), f(out[key]["end"]), "| ends", [f"{r[0]}:{f(r[3])}" for r in rows], "odd", odd)
    (ROOT / "data/season.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "data/curve.json").write_text(json.dumps(curves), encoding="utf-8")


if __name__ == "__main__":
    main()
