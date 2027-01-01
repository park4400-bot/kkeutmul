"""Regional cafe answers of the last four weeks from the GenRank.com API v2.

python src/genrank.py        about 300 calls the first time, 77 for each new week

GET /regions                                  neighbourhoods with a published cafe question
GET /questions/places-cafes--{region}/results the answers of six AI services, one week per call

The key comes from GENRANK_KEY, or from a masked window when that is not set. It
is never printed or saved. The answers are kept outside the repository, because
GenRank.com does not allow passing them on; shops.py and reviews.py read them.
GENRANK_DATA names another folder for them.
Source of the data: GenRank.com
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from regions import REGIONS

URL = "https://www.genrank.com/api/v2"
RAW = Path(os.environ.get("GENRANK_DATA") or Path(__file__).resolve().parents[2] / "genrank-data") / "cafes"
CATEGORY = "places-cafes"
WEEKS = 4
SPACING = 2.2  # seconds between calls; the limit is 30 a minute


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # the key must not follow a redirect to another address


def ask_key():
    import tkinter as tk
    from tkinter import simpledialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    key = simpledialog.askstring("GenRank API 키 입력", "GenRank API 키를 붙여넣으세요 (저장하지 않음)", show="●", parent=root)
    root.destroy()
    return (key or "").strip()


def call(key, path, **params):
    """One answer as a dict, or None when GenRank.com has nothing for this request."""
    url = f"{URL}{path}?" + urllib.parse.urlencode({"language": "ko", **params})
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}", "User-Agent": "dessert-season/1.0"})
    for attempt in range(3):
        time.sleep(SPACING)
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            text = error.read().decode("utf-8", "replace").replace(key, "[REDACTED]")[:300]
            if error.code == 401 or "QUOTA_EXCEEDED" in text:
                sys.exit(f"HTTP {error.code}: {text}")
            if error.code not in (429, 503):
                print(f"HTTP {error.code} for {path} {params}: {text}")
                return None
            time.sleep(min(int(error.headers.get("Retry-After") or 30), 90))
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            print(f"{type(error).__name__} for {path} {params}")
    return None


def main():
    key = os.environ.get("GENRANK_KEY", "").strip() or ask_key()
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        sys.exit("No usable key.")
    listed = call(key, "/regions") or sys.exit("The list of regions did not arrive.")
    slugs = [r["slug"] for r in listed["regions"] if r["slug"] in REGIONS
             and any(leaf["key"] == CATEGORY and leaf["published"] for leaf in r["leaves"])]
    results = lambda region, **week: call(key, f"/questions/{CATEGORY}--{region}/results", **week)
    newest = slugs and results(slugs[0])
    if not newest:
        sys.exit("The newest week did not arrive.")
    first = dt.date.fromisoformat(newest["week_start"])
    weeks = [str(first - dt.timedelta(weeks=n)) for n in range(WEEKS)]
    RAW.mkdir(parents=True, exist_ok=True)
    missing = 0
    for week in weeks:
        for region in slugs:
            target = RAW / f"{week}.{region}.json"
            if target.exists():
                continue
            data = results(region, week=week)
            if data:
                target.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            else:
                missing += 1
        print(week, len(list(RAW.glob(f"{week}.*.json"))), "of", len(slugs), "regions", flush=True)
    if missing > len(slugs) * WEEKS / 10:  # do not replace a full shop list with a thin one
        sys.exit(f"{missing} answers are missing.")


if __name__ == "__main__":
    main()
