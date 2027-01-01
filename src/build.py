"""Build the static site into docs/ from data/season.json and data/shops.json.

Run:  python src/build.py [https://your-site-address]
The address (optional) adds canonical links, og:url and sitemap.xml.
"""
import collections
import datetime as dt
import json
import math
import shutil
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

from desserts import ALL, ALWAYS, FADS, NEXT, NOTES, RECIPES, SEASONAL, STALLS, WAYS
from korea import ORDER, province
from regions import REGIONS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else ""
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()
SEASON = json.loads((ROOT / "data/season.json").read_text(encoding="utf-8"))
DATA = json.loads((ROOT / "data/shops.json").read_text(encoding="utf-8"))
FAD = json.loads((ROOT / "data/fads.json").read_text(encoding="utf-8"))
CURVE = json.loads((ROOT / "data/curve.json").read_text(encoding="utf-8"))
TREND = json.loads((ROOT / "data/trend.json").read_text(encoding="utf-8"))
RANK = json.loads((ROOT / "data/rank.json").read_text(encoding="utf-8"))
SHOPS, ANSWERS = DATA["shops"], DATA["answers"]
MAP = json.loads((ROOT / "data/map.json").read_text(encoding="utf-8"))
REVIEWS = json.loads((ROOT / "data/reviews.json").read_text(encoding="utf-8"))
CHECKED = json.loads((ROOT / "data/checked.json").read_text(encoding="utf-8"))  # menus also found outside the AI answers, looked up by hand
SITE = "끝물"
LIFT = json.loads((ROOT / "data/lift.json").read_text(encoding="utf-8"))
# Menus a shop card can show, the ones in front first.
SHOP_NAMES = {k: ALL[k][1] for k in ("strawberry", "meringue", *(k for k in SEASONAL if k != "hwajeon"), "dujjonku", *ALWAYS, *FADS)}
SHOP_NAMES |= {"ricecake": "떡·모찌", "cookie": "구움과자", "othercake": "케이크·타르트", "bread": "빵"}
WEEKS = sorted({i["week"] for s in SHOPS for i in s["items"].values()})
ASKED = "과 ".join(f"{m}월" for m in dict.fromkeys(int(w[5:7]) for w in WEEKS))  # months of the AI answers


def e(value):
    return escape(str(value), quote=True)


def date_of(offset):
    return dt.date(2026, 1, 1) + dt.timedelta(days=offset)  # offsets ignore leap days, see season.py


NOW = (TODAY.replace(year=2026, day=min(TODAY.day, 28) if TODAY.month == 2 else TODAY.day) - dt.date(2026, 1, 1)).days


def kdate(day):
    return f"{day.month}월\u00a0{day.day}일"


def kweek(week):
    return f"{kdate(dt.date.fromisoformat(week))} 주"


ASKED_IN = f"{kweek(WEEKS[0])}~{kweek(WEEKS[-1])} 측정"
CAFES = '<a href="https://www.genrank.com/ko-kr/c/places-cafes" target="_blank" rel="noopener">GenRank.com 카페 및 베이커리</a>'


def span(days):
    return f"{days}일" if days < 10 else f"{round(days / 7)}주"


def state(s):
    """(in season?, days left or days to wait, share of the season gone). Same as state() in app.js."""
    for now in (NOW, NOW + 365):
        if s["start"] <= now < s["end"]:
            return True, s["end"] - now, (now - s["start"]) / (s["end"] - s["start"])
    return False, (s["start"] - NOW) % 365, 0


def status(key):
    inside, days, _ = state(SEASON[key])
    return f"{span(days)}쯤 남음" if inside else f"{kdate(date_of(SEASON[key]['start']))}쯤 시작"


def live(key, tag="span"):
    """Text that app.js refreshes with today's date."""
    return f'<{tag} data-s="{SEASON[key]["start"]}" data-e="{SEASON[key]["end"]}">{status(key)}</{tag}>'


def topic(word):
    return word + ("은" if (ord(word[-1]) - 0xAC00) % 28 else "는")


def link(key, up):
    return f'{up}{"season" if key in SEASONAL else "menu"}/{ALL[key][0]}/'


def px(key, up, size):
    return f'<img class="px" src="{up}assets/px/{key}.png" width="{size}" height="{size}" alt="" loading="lazy">'


def json_ld(data):
    return f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", **data}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>'


def page(path, title, description, body, depth, extra="", name=""):
    """One page; name is its last step in the breadcrumb for search engines."""
    up = "../" * depth or "./"
    url = f"{BASE}/{path}" if BASE else ""
    canonical = f'<link rel="canonical" href="{e(url)}"><meta property="og:url" content="{e(url)}">' if BASE else ""
    if BASE and name:
        extra += json_ld({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE, "item": f"{BASE}/"}, {"@type": "ListItem", "position": 2, "name": name, "item": url}]})
    image = f"{BASE}/assets/og.png" if BASE else f"{up}assets/og.png"
    html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website"><meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{e(image)}"><meta name="twitter:card" content="summary_large_image">
{canonical}<meta name="theme-color" content="#ffd6da">
<link rel="icon" href="{up}assets/px/icon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Do+Hyeon&family=IBM+Plex+Sans+KR:wght@400;600&display=swap">
<link rel="stylesheet" href="{up}assets/style.css">{extra}</head>
<body data-root="{up}">
<header class="top"><a class="brand" href="{up}">끝물</a><nav><a href="{up}#rank">순위</a><a href="{up}#fads">유행</a><a href="{up}#regions">동네</a><a href="{up}#calendar">제철</a><a href="{up}about/">계산 방법</a></nav></header>
<main>{body}</main>
<footer class="band foot"><p><b>출처: <a href="https://www.genrank.com/ko-kr">GenRank.com</a></b> (AI 답변, 측정 주 {e(kweek(WEEKS[0]))}~{e(kweek(WEEKS[-1]))}) · 네이버 데이터랩 검색어트렌드 (2016년 1월~{kdate(dt.date.fromisoformat(RANK["to"]))})</p>
<p>날짜는 사람들이 검색하는 시기입니다. 가게가 실제로 파는 기간이 아니니 가기 전에 확인하세요.</p></footer>
<script src="{up}assets/app.js" defer></script></body></html>
"""
    target = OUT / path / "index.html" if not path.endswith(".html") else OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


def clock(key, up="./"):
    """Twelve hours from the day people start searching to the day it cools; app.js adds the ring and today's hand."""
    s = SEASON[key]
    return (f'<figure class="pic" data-fade><div class="clock" role="img" aria-label="찾기 시작한 날부터 식는 때까지를 12시간으로 그린 시계"><img class="px" src="{up}assets/px/clock.png" width="544" height="544" alt="">'
            f'<canvas width="136" height="136"></canvas><img class="px food" data-food src="{up}assets/px/{key}.png" width="128" height="128" alt=""><span class="today" hidden>오늘</span></div>'
            f'<figcaption><span data-from>{kdate(date_of(s["start"]))}<small>12시, 찾기 시작</small></span><span data-to>{kdate(date_of(s["end"]))}<small>한 바퀴 돌면 식는 때</small></span></figcaption></figure>')


def time_of_year(key):
    peak = SEASON[key]["peak"] % 365
    return "봄" if 59 <= peak < 151 else "여름" if 151 <= peak < 243 else "가을" if 243 <= peak < 320 else "겨울"


def first_day(month):
    return (dt.date(2026, month, 1) - dt.date(2026, 1, 1)).days


def months(zero):
    return "".join(f'<span style="left:{(first_day(m) - zero) % 365 / 3.65:.2f}%">{m}<u>월</u></span>' for m in range(1, 13))


def line_chart(key, zero, step):
    """Band for the usual season, then the ten-year average as a line, on an axis that starts at day zero."""
    a = (SEASON[key]["start"] - zero) % 365
    b = a + SEASON[key]["end"] - SEASON[key]["start"]
    parts = [(a, b)] if b <= 365 else [(a, 365), (0, b - 365)]
    bands = "".join(f'<i class="season" style="left:{x / 3.65:.2f}%;width:{(y - x) / 3.65:.2f}%"></i>' for x, y in parts)
    days = CURVE[key]["days"]
    path = "L".join(f"{x} {100 - days[(x + zero) % 365]:.4g}" for x in [*range(0, 364, step), 364])
    return (f'{bands}<svg viewBox="0 0 364 100" preserveAspectRatio="none" aria-hidden="true"><path class="area" d="M0 100L{path}L364 100Z"/><path class="line" d="M{path}"/></svg>'
            f'<i class="now" style="left:{(NOW - zero) % 365 / 3.65:.2f}%"></i>')


def season_rows(up):
    """One small line chart per dessert; the year starts four months ago, so seasons now on are in one piece."""
    zero = first_day((TODAY.month - 5) % 12 + 1)
    order = sorted(SEASON, key=lambda k: (not state(SEASON[k])[0], state(SEASON[k])[1]))
    rows = "".join(
        f'<a class="row" href="{up}season/{SEASONAL[k][0]}/" data-t="{time_of_year(k)}">{px(k, up, 40)}<b>{SEASONAL[k][1]}{where(k)}</b>{live(k, "em")}'
        f'<span class="mini">{line_chart(k, zero, 3)}</span></a>' for k in order)
    chips = "".join(f'<button type="button" aria-pressed="false" data-time="{t}">{t}</button>' for t in ("지금 철", "봄", "여름", "가을", "겨울", "전체"))
    return f'<div class="chips" role="group" aria-label="계절 고르기" data-times>{chips}</div><div class="cal" data-zero="{zero}"><div class="axis">{months(zero)}</div>{rows}</div>'


def big_chart(key):
    """Large chart of the average year with the peak in the middle; app.js adds the value under the pointer."""
    days, name = CURVE[key]["days"], SEASONAL[key][1]
    top = days.index(max(days))
    zero = first_day((date_of(top).month - 6) % 12 + 1)
    at = (top - zero) % 365 / 3.65
    grid = "".join(f'<i class="grid" style="bottom:{v}%"><span>{v}</span></i>' for v in (0, 50, 100))
    return f"""<figure class="chart" data-zero="{zero}" data-days="{json.dumps([round(v) for v in days], separators=(",", ":"))}">
<div class="plot" tabindex="0" role="img" aria-label="{name} 검색의 최근 {CURVE[key]["years"]}년 날짜별 평균. {kdate(date_of(top))}쯤 가장 높습니다.">{grid}{line_chart(key, zero, 1)}<i class="dot" style="left:{at:.2f}%"></i><b class="crest" style="left:{at:.2f}%">{kdate(date_of(top))}</b><span class="tip" hidden></span></div>
<div class="axis">{months(zero)}</div>
<figcaption><span><i class="k line"></i>{CURVE[key]["years"]}년 평균</span><span><i class="k season"></i>최근 다섯 번의 보통 철</span><span><i class="k now"></i>오늘</span></figcaption></figure>"""


def rank_section(up):
    def move(row, place):
        step = row["before"] - place
        return f'<span class="up">▲{step}<span class="sr"> 계단 오름</span></span>' if step > 0 else f'<span class="down">▼{-step}<span class="sr"> 계단 내림</span></span>' if step < 0 else '<span class="same">그대로</span>'
    def name(key):
        return f'<a href="{link(key, up)}">{ALL[key][1]}</a>{where(key)}'
    def line(place, row):
        size = f'{row["index"]:.0f}' if row["index"] >= 1 else "1 미만"
        return (f'<li><i class="no">{place}</i>{px(row["key"], up, 48)}<div><p>{name(row["key"])}{move(row, place)}</p>'
                f'<span class="track"><i class="bar" style="width:{max(row["index"], .5)}%"></i></span></div><em>{size}</em></li>')
    rows = list(enumerate(RANK["rows"], 1))
    top = "".join(f'<li>{px(r["key"], up, 128)}<p><i class="no">{n}</i>{name(r["key"])}{move(r, n)}</p></li>' for n, r in rows[:3])
    return f"""<section class="band" id="rank"><h2>요즘 많이 찾는 디저트</h2><p class="lead">최근 1주일 네이버 검색을 디저트 {len(rows)}가지로 비교했어요. 화살표는 그 전주와 견준 순위, 숫자는 1위를 100으로 본 값입니다.</p><p class="stale" data-stale="{RANK["to"]}" hidden></p>
<ol class="top3">{top}</ol><ol class="rank">{"".join(line(n, r) for n, r in rows[3:7])}</ol>
<details><summary>{len(rows)}위까지 모두 보기</summary><ol class="rank">{"".join(line(n, r) for n, r in rows[7:])}</ol></details></section>"""


def mood_of(now):
    return "지금 유행" if round(now) >= 50 else "식는 중" if round(now) >= 10 else "끝물"


def fad_section(up):
    """Fads from the newest peak to the oldest, each with its rise and fall."""
    weeks = [dt.date.fromisoformat(w) for w in FAD["weeks"]]
    cards = []
    for key, row in sorted(FAD["rows"].items(), key=lambda kv: kv[1].index(100), reverse=True):
        top, now = row.index(100), row[-1]
        mood = mood_of(now)
        year = "" if weeks[top].year == TODAY.year else "지난해 " if weeks[top].year == TODAY.year - 1 else f"{weeks[top].year}년 "
        fell = "가장 많이 찾은 주가 바로 지난주예요." if top == len(row) - 1 else f"지금은 그때의 {f'{now:.0f}%' if now >= 1 else '1%도 안 돼요'}{'예요.' if now >= 1 else '.'}"
        path = "L".join(f"{x} {100 - v:.4g}" for x, v in enumerate(row))
        right = len(row) - 1
        cards.append(f"""<li><div class="fad">{px(key, up, 64)}<p><a href="{link(key, up)}"><b>{ALL[key][1]}</b></a><span class="mood{' on' if round(now) >= 50 else ''}">{mood}</span></p></div>
<p>{year}{weeks[top].month}월에 가장 많이 찾았어요. {fell}</p>
<div class="mini"><svg viewBox="0 0 {right} 100" preserveAspectRatio="none" aria-hidden="true"><path class="area" d="M0 100L{path}L{right} 100Z"/><path class="line" d="M{path}"/></svg></div><p class="ends"><span>{weeks[0].year}년 {weeks[0].month}월</span><span>지난주</span></p></li>""")
    return f"""<section class="band head" id="fads"><h2>유행 디저트</h2><p class="lead">최근 1년 반 사이 갑자기 뜬 디저트를 가장 최근에 뜬 순서로 모았어요. 선은 디저트마다 가장 많이 찾은 주에 맞춰 그렸습니다.</p><ul class="fads">{"".join(cards)}</ul></section>"""


def more_than_usual(value):
    return f"평소의 {(100 + value) / 100:.1f}배쯤".replace(".0배", "배") if value >= 100 else f"평소보다 {value}% 더"


def lift_section(up):
    """Everyday menus under the seasons in which they are searched more than usual, this season first."""
    names = ("겨울", "봄", "여름", "가을")
    now = TODAY.month % 12 // 3
    columns = ""
    for n in range(4):
        season = names[(now + n) % 4]
        found = sorted(((v[season], k) for k, v in LIFT.items() if season in v), reverse=True)[:8]
        items = [f'<li><a href="{link(k, up)}">{px(k, up, 48)}<span><b>{ALL[k][1]}{where(k)}</b><small>{more_than_usual(v)}</small></span></a></li>' for v, k in found]
        more = f'<details><summary>{len(items) - 4}가지 더</summary><ul>{"".join(items[4:])}</ul></details>' if len(items) > 4 else ""
        columns += f'<div data-lift="{season}"><h3>{season}{"<small>지금</small>" if n == 0 else ""}</h3><ul>{"".join(items[:4])}</ul>{more}</div>'
    return f"""<section class="band" id="everyday"><h2>계절마다 더 찾는 메뉴</h2><p class="lead">과일 철이 아니어도 계절이 되면 생각나는 메뉴입니다. 최근 5년 가운데 4년 넘게 그 계절에 더 많이 찾은 것만 골랐어요.</p><div class="lifts">{columns}</div></section>"""


def by_region(slug):
    shops = [s for s in SHOPS if s["region"] == slug]
    ripe = lambda s: any(k in SEASON and state(SEASON[k])[0] for k in s["items"])
    # Menus in season first, then shops with a map address, then menus named in more weeks, then the newest answers.
    return sorted(shops, key=lambda s: (ripe(s), bool(s["place"]), max(len(i["weeks"]) for i in s["items"].values()), max(i["week"] for i in s["items"].values()), s["ais"]), reverse=True)


def near(slug, n=4, need=True):
    _, _, lat, lng = REGIONS[slug]
    def distance(other):
        _, _, a, b = REGIONS[other]
        return math.hypot(a - lat, (b - lng) * math.cos(math.radians(lat)))
    return sorted((r for r in REGIONS if r != slug and (by_region(r) or not need)), key=distance)[:n]


def shop_card(shop):
    label = REGIONS[shop["region"]][1]
    quotes, seen = "", set()
    for key in SHOP_NAMES:
        item = shop["items"].get(key)
        if item and item["text"] not in seen and len(seen) < 3:
            seen.add(item["text"])
            quotes += f'<blockquote>“{e(item["text"])}”<small>최근 {len(WEEKS)}주 가운데 {len(item["weeks"])}주 답에 나옴</small></blockquote>'
    keys = [k for k in SHOP_NAMES if k in shop["items"]]
    tags = "".join(f'<span>{SHOP_NAMES[k]}{" " + live(k, "small") if k in SEASON else ""}</span>' for k in keys)
    period = next((i["period"] for i in shop["items"].values() if i["period"]), None)
    week = max(i["week"] for i in shop["items"].values())
    ais = f'AI {shop["ais"]}곳이 언급' if shop["ais"] > 1 else "네이버 AI탭이 언급"
    source = (f'https://www.genrank.com/ko-kr/e/{quote(shop["slug"])}' if shop["slug"]
              else f'https://www.genrank.com/ko-kr/q/places-cafes--{shop["region"]}')
    name = e(shop["name"])
    review = "https://search.naver.com/search.naver?ssc=tab.blog.all&query=" + quote(f'{label} {shop["name"]} 딸기' if "strawberry" in shop["items"] else f'{label} {shop["name"]}')
    told = REVIEWS.get(f"{shop['region']}/{shop['place'] or shop['entity']}", {"posts": [], "said": None, "visit": False})
    visits = "".join(f'<li><a href="{e(p["url"])}" rel="noopener nofollow" target="_blank">{e(p["title"])}</a><small>블로그</small></li>' for p in told["posts"])
    if told["said"]:
        visits += f'<li>{e(told["said"])}<small>{"AI가 전한 방문자 평" if told["visit"] else "AI의 메뉴 설명"}</small></li>'
    found = CHECKED.get(f"{shop['region']}/{shop['place'] or shop['entity']}")
    if found:
        quotes += f'<p class="checked">{e(found["menu"])}: AI가 아닌 자료에서도 확인 (<a href="{e(found["url"])}" rel="noopener nofollow" target="_blank">{e(found["where"])}</a>){" · " + e(found["note"]) if "note" in found else ""}</p>'
    visits = f'<div class="visits"><h4>메뉴 이야기</h4><ul>{visits}</ul></div>' if visits else ""
    return f"""<li class="shop" data-k="{' '.join(shop['items'])}"><h3>{name}</h3><p class="tags">{tags}</p>{quotes}
<p class="meta">{f'<b>답변에 나온 기간: {e(period)}</b> · ' if period else ''}{e(kweek(week))} 측정 · {ais} · <a href="{e(source)}" rel="noopener" target="_blank">GenRank에서 보기</a></p>{visits}
<p class="acts"><a class="btn" href="https://map.naver.com/p/{'entry/place/' + e(shop['place']) if shop['place'] else 'search/' + quote(label + ' ' + shop['name'])}" rel="noopener" target="_blank">네이버 지도</a><a class="btn line" href="{e(review)}" rel="noopener" target="_blank">{"후기 더 찾기" if visits else "후기 찾기"}</a></p></li>"""


def picker(up, current=""):
    groups = {}
    for slug, (group, label, *_rest) in REGIONS.items():
        groups.setdefault(group, []).append((slug, label))
    options = "".join(f'<optgroup label="{g}">' + "".join(f'<option value="{s}"{" selected" if s == current else ""}>{l}</option>' for s, l in rows) + "</optgroup>" for g, rows in groups.items())
    return f"""<form class="pick" data-pick><label for="region">동네</label><div><select id="region"><option value="">동네 고르기</option>{options}</select><button type="submit" class="btn">가게 보기</button></div>
<p class="near">지금 있는 곳에서 가장 가까운 동네로 <geolocation lang="ko" data-geo><button type="button" class="link" data-near>위치로 찾기</button></geolocation></p>
<p class="msg" role="status" data-msg></p><div data-fix hidden><p><a class="btn line" href="ms-settings:privacy-location">윈도우 위치 설정 열기</a></p><p class="note">버튼을 눌러도 안 열리면 윈도우 시작 메뉴에서 설정 → 개인 정보 → 위치를 켜 주세요.</p></div></form>"""


STEPS = (20, 40, 100, 300)  # most shops in each colour but the darkest


def shade(n, steps=STEPS):
    return 1 + sum(n > s for s in steps)


def area_map():
    """Provinces coloured by shop count; app.js opens a window with the neighbourhoods of one."""
    areas = {k: {"n": 0, "regions": []} for k in ORDER}
    for slug, (_, label, *_rest) in REGIONS.items():
        shops = by_region(slug)
        menus = collections.Counter(k for s in shops for k in s["items"])
        top = [[SHOP_NAMES[k], n] for k, n in menus.most_common(5)]
        some = [[s["name"], ", ".join(SHOP_NAMES[k] for k in SHOP_NAMES if k in s["items"])] for s in shops[:3]]
        area = areas[province(slug)]
        area["n"] += len(shops)
        area["regions"].append([slug, label, len(shops), top, some])
    svg = "".join(f'<path class="c{shade(areas[k]["n"])}" data-area="{k}" d="{MAP["areas"][k]["path"]}"/>' for k in ORDER)
    names = "".join(f'<a href="#list-{k}" data-area="{k}" aria-haspopup="dialog" style="left:{MAP["areas"][k]["label"][0]}%;top:{MAP["areas"][k]["label"][1]}%">{k}<small>{areas[k]["n"]}<span class="sr">곳</span></small></a>' for k in ORDER)
    ends = (0, *STEPS)
    key = "".join(f'<li><i class="c{i + 1}"></i>{f"{ends[i] + 1}~{ends[i + 1]}" if i < 4 else f"{ends[4] + 1} 이상"}</li>' for i in range(5))
    lists = "".join(f'<h3 id="list-{k}">{k}</h3><p class=areas>' + "".join(f'<a href="region/{r[0]}/">{r[1]}<small>{r[2] or "없음"}</small></a>' for r in areas[k]["regions"]) + "</p>" for k in ORDER)
    return f"""<div class="korea"><div class="map"><svg viewBox="-1 -1 {MAP["size"][0] + 2} {MAP["size"][1] + 2}" aria-hidden="true">{svg}</svg>{names}</div>
<div class="side-note"><h3>가게 수</h3><ul class="key">{key}</ul><p class="note">동네를 여러 곳 물은 지역일수록 가게도 많습니다. 시도 경계는 대략 그렸고, 제주와 울릉도·독도는 실제보다 가깝게 옮겼습니다.</p></div></div>
<details><summary>목록으로 보기</summary>{lists}</details>
<dialog class="pop" data-pop aria-labelledby="pop-title"><div data-pop-body></div><button type="button" class="btn line" data-close>닫기</button></dialog>
<script>window.AREAS={json.dumps({k: v["regions"] for k, v in areas.items()}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>"""


def ending_section(up):
    """The seasons that end first, each with the neighbourhoods whose shops have it; app.js sorts them again for today."""
    order = sorted(SEASON, key=lambda k: (not state(SEASON[k])[0], state(SEASON[k])[1]))
    some = state(SEASON[order[0]])[0]
    cards = ""
    for n, key in enumerate(order):
        name = SEASONAL[key][1]
        have = collections.Counter(s["region"] for s in SHOPS if key in s["items"])
        if where(key):
            found = f'<p>{dict(street="길거리 간식이라", store="편의점·마트 간식이라", home="집에서 많이 만들어서")[WAYS[key][1][0]]} 카페에는 드물어요.</p><p class="areas"><a href="{link(key, up)}#how">구하는 방법 보기</a></p>'
        elif have:
            found = f'<p>AI 답변 속 가게 <b>{sum(have.values())}곳</b></p><p class="areas">' + "".join(f'<a href="{up}region/{r}/#{key}">{"서울 중구" if r == "seoul-jung" else REGIONS[r][1]}<small>{c}</small></a>' for r, c in have.most_common(3)) + "</p>"
        else:
            found = f'<p>AI 답변에서는 가게를 찾지 못했어요.</p><p class="areas"><a href="{link(key, up)}#how">지도에서 찾기</a></p>'
        cards += (f'<li{"" if n < 4 and (state(SEASON[key])[0] or not some) else " hidden"}><a class="what" href="{link(key, up)}">{px(key, up, 96)}<b>{name}</b></a>{live(key, "em")}{found}</li>')
    return f"""<section class="band" id="ending"><h2 data-ending>{"곧 끝나는 디저트와 파는 동네" if some else "곧 시작하는 디저트"}</h2>
<p class="lead">남은 날은 네이버 검색으로 계산했고, 파는 동네는 <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com</a>이 {ASKED}에 AI 6곳에 물은 답에서 찾았어요. 동네를 누르면 그 메뉴가 나온 가게만 보입니다.</p><p class="note">가게 자료: {CAFES}, {ASKED_IN}</p><ul class="ending">{cards}</ul></section>"""


def home():
    season = ("겨울", "봄", "여름", "가을")[TODAY.month % 12 // 3]
    # Without JavaScript one dessert stays; app.js moves through everything in season, in random order.
    key = min(SEASON, key=lambda k: (not state(SEASON[k])[0], state(SEASON[k])[1] if not state(SEASON[k])[0] else 0))
    inside, days, _ = state(SEASON[key])
    name = SEASONAL[key][1]
    head = f"{name}\n이번 철은 {span(days)}쯤 남았어요" if inside else f"{name}\n{kdate(date_of(SEASON[key]['start']))}쯤 시작해요"
    sold = {k: 0 if where(k) else sum(k in s["items"] for s in SHOPS) for k in SEASON}
    more = f" AI 답변에서는 가게 {sold[key]}곳에 이 메뉴가 나왔어요." if sold[key] else ""
    all_, strawberry, period = ANSWERS["all"], ANSWERS["berry"], ANSWERS["berry_period"]
    dots = "".join("<i class=on></i>" if i < period else "<i></i>" for i in range(strawberry))
    body = f"""<section class="hero"><div class="say"><p class="what-for">제철 디저트를 언제까지 찾는지, 우리 동네 어디서 파는지 알려 드려요.</p><p class="when">지금은 <b data-season>{season}</b></p><div data-fade><h1 data-title>{head}</h1>
<p data-sub>최근 다섯 번의 철에 {name} 검색은 보통 {kdate(date_of(SEASON[key]['end']))}쯤 정점의 절반으로 줄었어요.{more}</p></div>{picker('./')}</div>{clock(key)}</section>
{rank_section('./')}
{fad_section('./')}
<section class="band" id="regions"><h2>동네별 가게</h2><p class="lead">지역을 누르면 동네와 가게를 볼 수 있어요. 숫자는 GenRank.com이 {ASKED}에 AI 6곳에 물은 답에서 디저트 메뉴가 나온 가게 수이고, 많을수록 진합니다.</p><p class="note">가게 자료: {CAFES}, {ASKED_IN}</p>{area_map()}</section>
{ending_section('./')}
<section class="band tint" id="calendar"><h2>제철 디저트 열두 달</h2><p class="lead">선은 최근 10년 검색을 날짜별로 평균 낸 값이고, 분홍 띠는 최근 다섯 번의 보통 철입니다. 디저트마다 가장 높은 날에 맞춰 그려서, 서로의 검색량은 비교할 수 없어요.</p>{season_rows('./')}
</section>
{lift_section('./')}
<section class="band ask"><div><h2>AI는 딸기를 {strawberry}번 말하고<br>파는 기간은 {period}번만 알려줬어요</h2>
<p>{CAFES} 질문에서, AI 6곳에 전국 {len(REGIONS)}개 지역의 카페를 물은 답 {all_:,}건 가운데 딸기가 나온 답이 {strawberry}건입니다. 몇 월까지인지, 몇 월 한정인지 적은 답은 {period}건이었어요.</p><p><a href="about/">어떻게 셌는지 보기</a></p></div><div class="dots" role="img" aria-label="{strawberry}건 중 {period}건">{dots}</div></section>"""
    config = {k: [SEASONAL[k][1], s["start"], s["end"], sold[k]] for k, s in SEASON.items()}
    points = {s: [r[2], r[3]] for s, r in REGIONS.items()}
    page("", f"{SITE}: 제철 디저트, 언제까지 찾을까", "딸기, 붕어빵, 빙수, 무화과 디저트까지. 검색이 식는 때를 최근 다섯 번의 철로 계산하고, 요즘 디저트 순위와 우리 동네 가게를 보여 줍니다.", body, 0,
         f"<script>window.SEASON={json.dumps(config, ensure_ascii=False)};window.POINTS={json.dumps(points)}</script>"
         + (json_ld({"@type": "WebSite", "name": SITE, "url": f"{BASE}/", "inLanguage": "ko", "description": "제철 디저트를 언제까지 찾는지와 파는 동네를 보여 주는 사이트"}) if BASE else ""))


def region_pages():
    for slug, (group, label, *_rest) in REGIONS.items():
        shops = by_region(slug)
        links = "".join(f'<a href="../{n}/">{REGIONS[n][1]}<small>{len(by_region(n))}</small></a>' for n in near(slug))
        count = {k: sum(k in s["items"] for s in shops) for k in SHOP_NAMES}
        front = {k for k, n in collections.Counter(count).most_common(14) if n}  # the other menus open with one button
        chips = f'<button type="button" aria-pressed="true" data-f="">전체 {len(shops)}</button>' + "".join(
            f'<button type="button" aria-pressed="false" data-f="{k}"{"" if k in front else " hidden"}>{SHOP_NAMES[k]} {n}</button>' for k, n in count.items() if n)
        if sum(map(bool, count.values())) > len(front):
            chips += f'<button type="button" class="more" data-more>메뉴 {sum(map(bool, count.values())) - len(front)}가지 더 보기</button>'
        if shops:
            main = f"""<div class="chips" role="group" aria-label="디저트 고르기">{chips}</div><ul class="shops">{''.join(map(shop_card, shops))}</ul>"""
            head = f"{label}에서 찾은\n디저트 가게 {len(shops)}곳"
            warn = '<p class="warn">AI 답변에 나온 메뉴라 바뀌었을 수 있어요. 가기 전에 전화로 확인하세요.</p><button type="button" class="btn line" data-share>이 동네 공유</button><span class="msg" role="status" data-msg></span>'
            order = f"순위가 아닙니다. 지금 철인 메뉴가 나온 가게를 먼저, 그다음 여러 주에 걸쳐 나온 가게를 보여 줍니다. 모두 {ASKED}에 물은 답이라 다른 계절에는 메뉴가 다를 수 있어요. 따옴표 안은 AI의 답변입니다. "
        else:
            main = '<p class="empty">최근 4주 답변에는 이 동네의 디저트 메뉴가 나오지 않았어요. 가까운 동네를 먼저 보세요.</p>'
            head = f"{label}에서는\n아직 찾지 못했어요"
            warn = order = ""
        body = f"""<section class="band head"><p class="crumb"><a href="../../">처음</a> / {group}</p><h1>{head}</h1>{warn}</section>
<section class="band">{snack_line(slug)}{main}<h2>가까운 동네</h2><p class="areas">{links}</p>
<p class="note">{order}이 지역 AI 추천 순위는 <a href="https://www.genrank.com/ko-kr/q/places-cafes--{slug}" target="_blank" rel="noopener">GenRank.com의 {label} 카페 질문</a>에서 볼 수 있어요.</p></section>"""
        names = ", ".join(s["name"] for s in shops[:3])
        page(f"region/{slug}/", f"{label} 디저트 가게 {len(shops)}곳, 딸기·빙수·소금빵 | {SITE}",
             f"{label}에서 딸기 디저트, 머랭롤, 소금빵 같은 디저트 메뉴가 AI 답변에 나온 가게 {len(shops)}곳. {names} 등." if shops else f"{label}에서 가까운 동네의 제철 디저트 가게를 찾아 줍니다.", body, 2,
             json_ld({"@type": "ItemList", "name": f"{label}에서 AI 답변에 디저트 메뉴가 나온 가게", "itemListOrder": "https://schema.org/ItemListUnordered", "numberOfItems": len(shops),
                      "itemListElement": [{"@type": "ListItem", "position": n, "name": s["name"]} for n, s in enumerate(shops, 1)]}) if BASE and shops else "", f"{label} 디저트 가게")


PLACES = {"street": "길거리", "store": "편의점·마트", "home": "집에서"}


def where(key):
    """Small label for snacks that are not mainly sold in cafes."""
    main = WAYS.get(key, ("", ["cafe"]))[1][0]
    return f'<small class="at">{PLACES[main]}</small>' if main in PLACES else ""


def recipe(key):
    """A short recipe on the page itself, with a search for more."""
    dish, about_it, needs, steps = RECIPES[key]
    return (f'<h3>집에서 {dish} 만들기</h3><p>{about_it}</p><p><b>재료</b> {needs}</p><ol class="steps">{"".join(f"<li>{x}</li>" for x in steps)}</ol>'
            f'<p class="note">기본 방법만 간단히 적었습니다. 단맛은 입맛에 맞게 조절하세요. <a href="https://search.naver.com/search.naver?query={quote(dish + " 만드는 법")}" rel="noopener" target="_blank">네이버에서 더 찾기</a></p>')


def first_step(key):
    """Button at the top of a dessert's page, so nobody has to scroll past the chart to get it."""
    if not where(key):
        return f'<p><a class="btn" href="#how">{"파는 동네 보기" if any(key in s["items"] for s in SHOPS) else "어디서 구할까"}</a></p>'
    word, ways = WAYS[key]
    return f'<p>{f"""<a class="btn" href="#recipe">{RECIPES[key][0]} 만드는 법 보기</a>""" if ways[0] == "home" else """<a class="btn" href="#how">어디서 구할까</a>"""}</p>'


def spot_name(slug):
    group, label, *_rest = REGIONS[slug]
    return f"서울 {label}" if group == "서울" else label  # districts like 중구 exist in several cities


def map_url(words):
    return "https://map.naver.com/p/search/" + quote(words)


def sold_in(key):
    """How to get it: shops from the AI answers, a map search in a chosen neighbourhood, a shop on the corner, a recipe."""
    have, name = collections.Counter(s["region"] for s in SHOPS if key in s["items"]), SHOP_NAMES.get(key, ALL[key][1])
    word, ways = WAYS.get(key, (name.removesuffix(" 디저트") if name.endswith("디저트") and not have else name, ["cafe"]))
    links = "".join(f'<a href="../../region/{r}/#{key}">{REGIONS[r][1]}<small>{have[r]}</small></a>' for r in REGIONS if have[r])
    season_note = f"{ASKED}에 물은 답이라 철이 아니면 팔지 않을 수 있어요." if key in SEASONAL else "메뉴는 바뀔 수 있으니 가기 전에 확인하세요."
    note = f"<p>{NOTES[key]}</p>" if key in NOTES else ""
    found = f"<h2{' id="how"' if ways == ["cafe"] else ""}>{name} 메뉴가 나온 동네</h2><p>{CAFES} 질문의 답 기준입니다. {ASKED_IN}. {season_note}</p>{note}<p class=areas>{links}</p>" if links else ""
    if ways == ["cafe"] and links:
        return found
    close, brand = NEXT.get(key, ("", ""))
    if close and not links:  # never leave the page without a shop to go to
        have = collections.Counter(s["region"] for s in SHOPS if close in s["items"])
        links_close = "".join(f'<a href="../../region/{r}/#{close}">{REGIONS[r][1]}<small>{have[r]}</small></a>' for r in REGIONS if have[r])
        found = f'<h2>대신 {SHOP_NAMES[close]} 파는 가게</h2><p>{CAFES} 질문의 답에 {name} 가게가 없어, 가장 비슷한 메뉴로 모았습니다. {ASKED_IN}</p><p class="areas">{links_close}</p>'
    out = lambda words, text, line=False: f'<a class="btn{" line" if line else ""}" data-map="{e(words)}" href="{e(map_url(words))}" rel="noopener" target="_blank">{text}</a>'
    cards = ""
    for way in ways:
        if way == "street":
            if key in STALLS:
                picks = ", ".join(f"<b>{x}</b>" for x in STALLS[key])
                one = "을 고르면" if len(STALLS[key]) == 1 else " 가운데 하나를 고르면"
                one = "를 고르면" if STALLS[key] == ["군고구마"] else one
                cards += (f'<li><h3>길거리</h3><p>가슴속 3천원은 이용자 제보로 만든 노점 지도입니다. 열리면 왼쪽 위 <b>간식 종류</b>에서 {picks}{one} 가까운 노점만 나옵니다.</p>'
                          f'<p class="go"><a class="btn" href="https://web.threedollars.co.kr/" rel="noopener" target="_blank">가슴속 3천원에서 {word} 찾기</a>{out(word, "네이버 지도에서 찾기", True)}</p></li>')
            else:
                cards += f'<li><h3>길거리</h3><p>노점은 지도에 없는 곳이 많습니다.</p><p class="go">{out(word, f"지도에서 {word} 찾기")}</p></li>'
        elif way == "store":
            cards += f'<li><h3>편의점·마트</h3><p>{topic({"steamedbun": "호빵", "sweetpotato": "군고구마"}.get(key, word))} 가까운 편의점이나 마트에서도 찾아볼 만합니다. 파는 곳인지는 확인하지 못했어요.</p><p class="go">{out("편의점", "지도에서 편의점 찾기")}</p></li>'
        elif way == "home":
            cards += f'<li id="recipe">{recipe(key)}</li>'
        elif not links:
            cards += f'<li><h3>가게</h3><p>AI 답변에서는 {name} 파는 가게를 가려내지 못했어요. 지도에서 직접 찾아보세요.</p>{note}<p class="go">{out(word, f"지도에서 {word} 찾기")}{out(brand, f"지도에서 {brand} 찾기", True) if brand else ""}</p></li>'
    groups = {}
    for slug, (group, label, *_rest) in REGIONS.items():
        groups.setdefault(group, []).append(f'<option value="{spot_name(slug)}">{label}</option>')
    pick = f'<p class="in"><label for="area">동네</label><select id="area" data-area-pick><option value="">전국</option>{"".join(f"""<optgroup label="{g}">{"".join(o)}</optgroup>""" for g, o in groups.items())}</select></p>' if "data-map" in cards else ""
    return f'<h2 id="how">어디서 구할까</h2>{pick}<ul class="ways">{cards}</ul>{found}' if cards else found


def snack_line(slug):
    """Street and shop snacks for a neighbourhood page; app.js shows the ones people look for today."""
    label = REGIONS[slug][1]
    spans = {k: (SEASON[k]["start"], SEASON[k]["end"]) for k in ("bungeo", "hotteok", "eggbread", "steamedbun", "sweetpotato")}
    spans |= {"deli": (243, 424), "icecream": (59, 243)}  # the seasons of lift.json: autumn and winter, spring and summer
    inside = lambda s, t: any(s <= n < t for n in (NOW, NOW + 365))
    items = "".join(f'<a href="{e(map_url(spot_name(slug) + " " + WAYS[k][0]))}" data-when="{s},{t}"{"" if inside(s, t) else " hidden"} rel="noopener" target="_blank">{px(k, "../../", 32)}{WAYS[k][0]}</a>' for k, (s, t) in spans.items())
    return f'<div class="snacks"><h2>지금 이 동네에서 찾아볼 군것질</h2><p>누르면 네이버 지도에서 {label} 주변을 찾습니다. 파는 곳이 있는지는 확인하지 못했어요.</p><p class="areas">{items}</p></div>'


def menu_pages():
    """Desserts without a season of their own: recent searches, rank and neighbourhoods."""
    for key, (slug, name, words) in {**ALWAYS, **FADS}.items():
        fad = key in FADS
        first = dt.date.fromisoformat(FAD["weeks"][0] if fad else TREND[key]["from"])
        row = FAD["rows"][key] if fad else TREND[key]["weeks"]
        top, now, right = row.index(max(row)), row[-1], len(row) - 1
        best = first + dt.timedelta(weeks=top)
        place = next((n for n, r in enumerate(RANK["rows"], 1) if r["key"] == key), None)
        count = len(RANK["rows"])
        says = {"지금 유행": "한창이에요", "식는 중": "식는 중이에요", "끝물": "끝물이에요"}
        head = f"{topic(name)} 지금\n{says[mood_of(now)]}" if fad else f"{topic(name)} 요즘\n{count}가지 가운데 {place}위"
        lifts = sorted(LIFT.get(key, {}).items(), key=lambda kv: -kv[1])
        when_more = f"<p>{f'{lifts[0][0]}과 {lifts[1][0]}에 많이 찾아요. ' if len(lifts) > 1 else ''}{lifts[0][0]}에는 {more_than_usual(lifts[0][1])} 찾습니다.</p>" if lifts else ""
        fell = "가장 많이 찾은 주가 바로 지난주예요." if top == right else f"지난주 검색은 그때의 {f'{now:.0f}%예요' if now >= 1 else '1%도 안 돼요'}."
        rank = f'<p>최근 1주일 네이버 검색을 디저트끼리 견준 <a href="../../#rank">순위</a>입니다.</p>' if place else f'<p>갑자기 뜬 디저트라 순위 대신 <a href="../../#fads">유행 디저트</a>에 모았어요.</p>'
        path = "L".join(f"{x} {100 - v:.4g}" for x, v in enumerate(row))
        grid = "".join(f'<i class="grid" style="bottom:{v}%"><span>{v}</span></i>' for v in (0, 50, 100))
        ticks = "".join(f'<span style="left:{100 * n / right:.2f}%">{d.year}년{" 7월" if d.month == 7 else ""}</span>' for n in range(right)
                        for d in [first + dt.timedelta(weeks=n)] if d.month in ((1, 7) if fad else (1,)) and d.day <= 7 and n < right * .9)
        when = f"{best.year}년 {best.month}월"
        body = f"""<section class="band head side"><div><p class="crumb"><a href="../../">처음</a> / <a href="../../{'#fads' if fad else '#rank'}">{'유행' if fad else '순위'}</a></p><h1>{head}</h1>
<p>{'최근 1년 반' if fad else '최근 3년'} 가운데 {when}에 가장 많이 찾았어요. {fell}</p>{when_more}{rank}{first_step(key)}</div>{px(key, '../../', 224)}</section>
<section class="band"><h2>검색이 어떻게 변했을까</h2><p class="lead">주마다 얼마나 찾았는지 그렸습니다. 가장 많이 찾은 주가 100입니다.</p>
<figure class="chart" data-from="{first}" data-days="{json.dumps([round(v) for v in row], separators=(",", ":"))}"><div class="plot" tabindex="0" role="img" aria-label="{name} 주별 검색. {when}에 가장 높습니다.">{grid}<svg viewBox="0 0 {right} 100" preserveAspectRatio="none" aria-hidden="true"><path class="area" d="M0 100L{path}L{right} 100Z"/><path class="line" d="M{path}"/></svg><i class="dot" style="left:{100 * top / right:.2f}%"></i><b class="crest" style="left:{100 * top / right:.2f}%;transform:translateX(-{100 * top / right:.0f}%)">{when}</b><span class="tip" hidden></span></div><div class="axis">{ticks}</div></figure>
<p class="note">검색어: {', '.join(words)}. 네이버 데이터랩의 상대값이며 검색 횟수가 아닙니다.</p>{sold_in(key)}</section>"""
        page(f"menu/{slug}/", f"{name} 요즘 얼마나 찾을까, 어디서 구할까 | {SITE}", f"{name} 검색이 {'최근 1년 반' if fad else '최근 3년'} 동안 어떻게 변했는지와 {name} 구하는 곳을 보여 줍니다.", body, 2, name=name)


def season_pages():
    for key, (slug, name, words) in SEASONAL.items():
        s = SEASON[key]
        winter = " 겨울" if s["end"] > 365 else ""
        before = [y[0] for y in s["years"][:-5]]
        shift = round((s["end_before"] - s["end"]) / 7) if s["end_before"] else 0
        change = (f' 그 전({before[0]}~{before[-1]}년{winter})에는 보통 {kdate(date_of(s["end_before"]))}쯤이었으니, <b>{abs(shift)}주쯤 {"빨라졌어요" if shift > 0 else "늦어졌어요"}.</b>' if abs(shift) >= 2 else "")
        recent = sorted(y[3] for y in s["years"][-5:])
        rows = "".join(f'<tr><th scope="row">{y}년{winter}</th><td>{kdate(date_of(a))}</td><td>{kdate(date_of(p))} 주</td><td>{kdate(date_of(z))}</td></tr>' for y, a, p, z in reversed(s["years"]))
        skipped = f"<p class=note>{', '.join(f'{y}년' for y in s['odd'])}에 철과 상관없이 검색이 한 번 튄 기록은 뺐습니다.</p>" if s["odd"] else ""
        place = next((n for n, r in enumerate(RANK["rows"], 1) if r["key"] == key), None)
        ranked = f' 최근 1주일 검색은 {len(RANK["rows"])}가지 가운데 <a href="../../#rank">{place}위</a>예요.' if place else ""
        body = f"""<section class="band head side"><div><p class="crumb"><a href="../../">처음</a> / <a href="../../#calendar">제철</a></p><h1>{topic(name)} 보통\n{kdate(date_of(s['end']))}쯤 식어요</h1>
<p class="big">{live(key)}</p><p>최근 다섯 번은 {kdate(date_of(recent[0]))}에서 {kdate(date_of(recent[-1]))} 사이에 식었어요.{change}</p><p>보통 {kdate(date_of(s['start']))}쯤 찾기 시작해 {kdate(date_of(s['peak']))}부터 한 주 동안 가장 많이 찾습니다.{ranked}</p>{first_step(key)}</div>{px(key, '../../', 224)}</section>
<section class="band"><h2>1년 중 언제 많이 찾을까</h2><p class="lead">최근 {CURVE[key]['years']}년의 검색을 날짜별로 평균 냈습니다. 가장 높은 날이 100입니다.</p>{big_chart(key)}
<details><summary>연도별 기록 보기</summary><table><thead><tr><th scope="col">해</th><th scope="col">찾기 시작</th><th scope="col">가장 많이</th><th scope="col">식은 날</th></tr></thead><tbody>{rows}</tbody></table></details>{skipped}
<p class="note">검색어: {', '.join(words)}. 네이버 데이터랩의 상대값이며 검색 횟수가 아닙니다.</p>{sold_in(key)}</section>"""
        page(f"season/{slug}/", f"{name} 언제까지? 보통 {kdate(date_of(s['end']))}쯤 | {SITE}", f"{name} 검색이 정점의 절반으로 줄어든 날을 {s['years'][0][0]}년부터 해마다 보여 줍니다. 최근 다섯 번은 {kdate(date_of(recent[0]))}에서 {kdate(date_of(recent[-1]))} 사이.", body, 2, name=name)


def about():
    body = f"""<section class="band head"><h1>이렇게 계산했어요</h1></section><section class="band text">
<h2>식는 때</h2><p>네이버 데이터랩 검색어트렌드의 주별 값을 3주 평균으로 고른 뒤, 해마다 정점을 찾습니다. 정점 앞뒤로 검색이 절반 이상인 기간이 철이고, 절반 아래로 내려가기 직전 주의 마지막 날이 식는 때입니다. 최근 다섯 번 가운데 중간값을 씁니다. 2016년부터의 기록은 디저트별 페이지에 모두 있습니다. 딸기 디저트와 붕어빵은 예전보다 3주쯤 일찍 식어서 오래된 해를 섞지 않았습니다.</p>
<h2>꺾은선 그래프</h2><p>해마다 검색이 가장 많은 주를 100으로 맞춘 뒤, 최근 10년을 같은 날짜끼리 평균 냈습니다. 검색량이 많은 해 하나가 평균을 좌우하지 않게 하려는 것입니다. 원래 자료가 주별 값이라 주와 주 사이의 날짜는 직선으로 이었습니다. 검색이 엉뚱한 때 한 번 튄 해({", ".join(f"{SEASONAL[k][1]} {y}년" for k, s in SEASON.items() for y in s["odd"])})는 뺐습니다.</p>
<p>검색이 식어도 파는 가게가 있고, 검색이 많아도 일찍 끝내는 가게가 있습니다.</p>
<h2>순위</h2><p>디저트 {len(RANK["rows"])}가지의 검색어 묶음을 네이버에 물어 최근 1주일을 더했습니다. 한 번에 다섯 가지까지만 비교할 수 있어, 모든 요청에 티라미수를 함께 넣고 그 값으로 눈금을 맞췄습니다. 네이버 자료는 하루 단위라 순위도 어제까지의 결과입니다. 묶음에 어떤 검색어를 넣느냐에 따라 순위가 달라질 수 있습니다. 지명으로도 찾는 화전과 장보기 검색이 많은 딸기잼은 순위에서 뺐습니다. 요거트 아이스크림에는 가게 이름 ‘요아정’이 함께 들어 있습니다.</p>
<h2>계절마다 더 찾는 메뉴</h2><p>아이스크림이나 밀크티처럼 1년 내내 찾는 메뉴는 철을 정하지 않았습니다. 대신 계절마다 가운데쯤 되는 주의 검색을 그해의 가운데쯤 되는 주와 견주었습니다. 최근 5년 가운데 4년 넘게 5% 이상 많았던 계절만 적었고, 숫자는 다섯 해의 중간값입니다. 몇 주만 크게 유행해 계절로 보기 어려운 두바이 초콜릿과 탕후루는 뺐습니다.</p>
<h2>묶는 법</h2><p>딸기 케이크와 딸기 뷔페, 쑥떡과 쑥라떼처럼 주재료가 같은 디저트는 하나로 합쳤습니다. 화이트데이 사탕이나 빼빼로처럼 하루를 위한 디저트는 넣지 않았습니다.</p>
<h2>유행 디저트</h2><p>최근 1년 반 안에, 그 전 어느 주보다 5배 넘게 찾은 주가 있는 디저트입니다. 순위에는 넣지 않았습니다. 지난주 검색이 가장 많던 주의 절반 이상이면 ‘지금 유행’, 10% 이상이면 ‘식는 중’, 그보다 적으면 ‘끝물’로 적습니다. 우베 디저트에는 재료 이름으로만 찾은 검색이, 호박인절미에는 떡집 이름 ‘창억떡’이, 과일 찹쌀떡에는 가게 이름 ‘한정선’이 함께 들어 있습니다.</p>
<h2>그림</h2><p>디저트 그림은 실제 모습을 참고해 코드로 그린 픽셀 그림입니다. 특정 가게의 메뉴가 아닙니다.</p>
<h2>가게</h2><p>GenRank.com이 매주 AI 6곳에 묻는 지역별 카페 질문의 답을 썼습니다. {len(REGIONS)}개 지역, 4주, 답변 {ANSWERS['all']:,}건입니다. 가게와 메뉴 문장은 지도 주소가 함께 나오는 네이버 AI탭 답변에서 뽑았습니다. 지도 주소 없이 다른 AI만 말한 가게는 AI 2곳 이상이 똑같이 말했을 때만 넣었고({sum(not s['place'] for s in SHOPS)}곳), 지도 단추는 이름 검색으로 연결됩니다. 에이드나 밀크티 같은 음료만 나온 가게는 넣지 않았습니다. 가게마다 측정한 주를 적었습니다.</p>
<p>붕어빵이나 계란빵 같은 군것질은 카페 질문의 답에 거의 나오지 않습니다. 그래서 길거리, 편의점·마트, 집에서로 나누고 지도 검색이나 간단한 만드는 법을 넣었습니다. 스타벅스나 투썸플레이스처럼 어느 동네에나 있는 대형 프랜차이즈는 가게 목록에서 뺐고, 지점이 몇 곳인 작은 브랜드는 남겼습니다. 한 가게가 두 동네의 답에 나오면 한 번만 셉니다. 이 분류와 만드는 법은 자료로 계산한 것이 아니라 직접 정한 것입니다. 표시가 없는 메뉴는 카페나 디저트 가게에서 찾는 메뉴입니다.</p><p>‘메뉴 이야기’는 AI가 답의 근거로 인용한 블로그 글 가운데 제목에 가게 이름과 메뉴가 함께 있는 글과, AI가 메뉴를 설명하거나 방문자 평을 전한 문장입니다. 주차나 위생처럼 메뉴와 관계없는 내용은 뺐습니다. 본문은 옮기지 않고 원문으로 연결합니다. 광고 글인지는 확인하지 못했고, 찾지 못한 가게에는 이 칸이 없습니다.</p><p>AI가 말한 내용이라 틀릴 수 있습니다. 문장마다 최근 {len(WEEKS)}주 가운데 몇 주의 답에 그 메뉴가 나왔는지 적었습니다. 파는 곳이 적은 디저트의 가게 25곳은 2027년 1월 1일에 웹에서 따로 찾아봤고, 메뉴가 확인된 {len(CHECKED)}곳에는 근거를 연결했습니다. 나머지 가게는 전화나 방문으로 확인하지 않았습니다. 가게 순서는 맛이나 판매량 순위가 아닙니다.</p>
<h2>딸기 {ANSWERS['berry']}건, 기간 {ANSWERS['berry_period']}건</h2><p>답변에 ‘딸기’가 있으면 셌고, 딸기가 나온 문장에 ‘12월부터 3월까지’나 ‘12월 한정’처럼 달이 적혀 있으면 기간을 알려준 답으로 셌습니다. 글자를 찾아 센 값이라 ‘겨울 한정’처럼 달이 없는 표현은 빠집니다. 딸기가 나온 답은 네이버 AI 답변에 많이 몰려 있습니다.</p>
<h2>위치</h2><p>가까운 동네는 브라우저 안에서만 계산합니다. 위치를 저장하거나 보내지 않습니다.</p></section>"""
    page("about/", f"계산 방법 | {SITE}", "디저트 검색이 식는 때와 가게 목록을 어떤 자료로 어떻게 계산했는지 설명합니다.", body, 1, name="계산 방법")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "src/assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    home(); region_pages(); season_pages(); menu_pages(); about()
    pages = sorted(p.parent.relative_to(OUT).as_posix() for p in OUT.rglob("index.html"))
    if BASE:
        urls = "".join(f"<url><loc>{BASE}/{'' if p == '.' else p + '/'}</loc><lastmod>{TODAY}</lastmod></url>" for p in pages)
        (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print(len(pages), "pages;", len(SHOPS), "shops; base", BASE or "(none)")


if __name__ == "__main__":
    main()
