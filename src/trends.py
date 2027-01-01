"""Naver search trend download (NAVER API HUB).

python src/trends.py rank          ranking and fads up to yesterday -> data/rank.json, data/fads.json (18 calls)
python src/trends.py season rank   also the weekly series since 2016 (files already saved are skipped)

Keys come from NAVER_ID and NAVER_SECRET, or from a masked window when those are
not set. They are never printed or saved.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from desserts import ALL, ANCHOR, FADS, SEASONAL, UNRANKED

URL = "https://naverapihub.apigw.ntruss.com/search-trend/v1/search"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT.parent / "naver-trends"
YESTERDAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date() - dt.timedelta(days=1)


def ask_keys():
    import tkinter as tk
    found = []
    root = tk.Tk()
    root.title("네이버 API 키 입력")
    root.resizable(False, False)
    root.attributes("-topmost", True)
    tk.Label(root, text="인증 정보의 두 값을 붙여넣으세요 (저장하지 않음)").pack(padx=16, pady=(16, 8), anchor="w")
    entries = []
    for label in ("Client ID", "Client Secret"):
        tk.Label(root, text=label).pack(padx=16, anchor="w")
        entries.append(tk.Entry(root, show="●", width=52))
        entries[-1].pack(padx=16, pady=(0, 8))
    note = tk.Label(root, text="", fg="#b00020")
    note.pack(padx=16, anchor="w")

    def submit(_=None):
        values = [x.get().strip() for x in entries]
        if all(v and v.isascii() and v.isprintable() and " " not in v for v in values):
            found.extend(values)
            root.destroy()
        else:
            note.config(text="두 칸을 모두 채워 주세요. 빈칸이나 한글은 넣을 수 없습니다.")

    row = tk.Frame(root)
    row.pack(padx=16, pady=12, anchor="e")
    tk.Button(row, text="확인", width=10, command=submit).pack(side="left", padx=4)
    tk.Button(row, text="취소", width=10, command=root.destroy).pack(side="left")
    root.bind("<Return>", submit)
    root.bind("<Escape>", lambda _: root.destroy())
    root.after(100, lambda: (root.lift(), entries[0].focus_force()))
    root.mainloop()
    return found


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def call(keys, names, start, unit):
    body = {"startDate": str(start), "endDate": str(YESTERDAY), "timeUnit": unit,
            "keywordGroups": [{"groupName": n, "keywords": ALL[n][2]} for n in names]}
    request = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"), method="POST", headers={
        "X-NCP-APIGW-API-KEY-ID": keys[0], "X-NCP-APIGW-API-KEY": keys[1],
        "Content-Type": "application/json", "User-Agent": "dessert-season/1.0"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))["results"]
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        for key in keys:
            text = text.replace(key, "[REDACTED]")
        sys.exit(f"HTTP {error.code} for {names}: {text[:300]}")
    finally:
        time.sleep(0.3)


def season(keys):
    RAW.mkdir(exist_ok=True)
    for key in SEASONAL:
        target = RAW / f"season.{key}.json"
        if not target.exists():
            results = call(keys, [key], "2016-01-01", "week")
            target.write_text(json.dumps(results[0]["data"]), encoding="utf-8")
            print("season", key, len(results[0]["data"]))


def daily(keys):
    """Daily values of every dessert on one scale, joined through the anchor."""
    start = YESTERDAY - dt.timedelta(days=20)
    others = [k for k in ALL if k != ANCHOR and k not in UNRANKED]
    series, last_days = {}, []
    for i in range(0, len(others), 4):
        group = {r["title"]: {d["period"]: d["ratio"] for d in r["data"]} for r in call(keys, [ANCHOR, *others[i:i + 4]], start, "date")}
        base = sum(group[ANCHOR].values())
        last_days.append(max(group[ANCHOR]))
        for key, days in group.items():
            series.setdefault(key, {d: v / base for d, v in days.items()})
    return series, min(last_days)  # the newest day every request has


def rank(series, last):
    """Sum of the last 7 days against the 7 before."""
    last = dt.date.fromisoformat(last)
    total = lambda key, back: sum(series.get(key, {}).get(str(last - dt.timedelta(days=back + n)), 0) for n in range(7))
    now, before = ({k: total(k, back) for k in ALL if k not in UNRANKED} for back in (0, 7))
    order = lambda scores: sorted(scores, key=scores.get, reverse=True)
    top, old = max(now.values()), order(before)
    rows = [{"key": k, "index": round(100 * now[k] / top, 1), "before": old.index(k) + 1,
             "change": round(100 * (now[k] / before[k] - 1)) if before[k] else None} for k in order(now)]
    (ROOT / "data/rank.json").write_text(json.dumps({"to": str(last), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("rank to", last, [(ALL[r["key"]][1], r["index"], r["before"], r["change"]) for r in rows])


def fads(results):
    """Weekly searches of each fad over the last 78 full weeks; its own best week is 100."""
    found = {r["title"]: {d["period"]: d["ratio"] for d in r["data"]} for r in results}
    weeks = sorted({w for days in found.values() for w in days})
    if dt.date.fromisoformat(weeks[-1]) + dt.timedelta(days=6) > YESTERDAY:
        weeks.pop()  # the running week is not complete yet
    weeks = weeks[-78:]
    rows = {k: [days.get(w, 0) for w in weeks] for k, days in found.items()}
    out = {"weeks": weeks, "rows": {k: [round(100 * v / max(row), 1) for v in row] for k, row in rows.items()}}
    (ROOT / "data/fads.json").write_text(json.dumps(out), encoding="utf-8")
    print("fads to the week of", weeks[-1], {FADS[k][1]: row[-1] for k, row in out["rows"].items()})


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    jobs = sys.argv[1:] or ["rank"]
    keys = [os.environ.get("NAVER_ID", ""), os.environ.get("NAVER_SECRET", "")]
    if not all(keys):
        keys = ask_keys()
    if not keys:
        sys.exit("CANCELLED")
    if "season" in jobs:
        season(keys)
    if "rank" in jobs:
        rank(*daily(keys))
        names, start = list(FADS), YESTERDAY - dt.timedelta(weeks=80)
        fads([r for i in range(0, len(names), 5) for r in call(keys, names[i:i + 5], start, "week")])
    print("DONE")


if __name__ == "__main__":
    main()
