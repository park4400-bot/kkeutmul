"""What is said about the food of each shop, from the saved GenRank.com answers: python src/reviews.py

posts: titles of blog posts the AI answers cited, as links to the original, if the title names a menu.
said:  one sentence of an AI answer that describes the menu; "visit" marks those passing on visitors' reviews.
The NAVER blog search API is not used: its terms do not allow storing results or picking from them.
Output: data/reviews.json  {"<region>/<place id>": {"posts": [{"title", "url"}], "said": "...", "visit": true}}
"""
import collections
import html
import json
import re
from urllib.parse import parse_qs, urlsplit

from shops import ROOT, RULES, answer_files, clean, sections

PARTICLE = r"(?=$|[^가-힣A-Za-z0-9]|에서|에|은|는|이|가|을|를|의|와|과|로|도|만)"
LIST = re.compile(r"위생|아깝|아쉬|불친절|별로|\d+\s?(?:곳|선)|모음|총정리\.")
SAID = re.compile(r"(?:평|후기|평가|반응)(?:이|가|도|들이)?\s?(?:있|많|좋|탄탄|꾸준)|호평")
FOOD = re.compile(r"케이크|케익|타르트|머랭롤|크로플|와플|티라미수|푸딩|쿠키|휘낭시에|마들렌|스콘|크루아상|크림빵|소금빵|팥빵|메론빵|굴뚝빵|바게트|깜빠뉴|치아바타|베이글|도넛|카스테라|수플레|팬케이크|빙수|젤라또|아이스크림|파르페|파이(?!프)|모찌|찹쌀떡|인절미|약과|에그타르트|몽블랑|롤케이크|파운드|카이막|토스트|샌드|브라우니|갸또|구움과자|라떼|라테|아인슈페너|에이드|밀크티|말차|블랙플랑|딸기|무화과|고구마")
TASTE = re.compile(r"맛있|맛이|맛을|맛도|맛집|고소|달콤|부드러|부드럽|진한|진하|촉촉|바삭|쫀득|상큼|담백|풍미|인기|시그니처|대표|추천|유명|특징|호평|강점")
OTHER = re.compile(r"위생|청결|화장실|벌레|주차|웨이팅|영업|운영|\d:\d\d|평점|리뷰\)|★|아쉬|아깝|별로|불친절|역 |번 출구|위치|확인이|확인하|어울립|마시고 싶을|먹고 싶을|곁들이고|다이닝코드|\d원|복합문화공간")
SKIP = {"gg-ansan/오브"}  # cited posts are about another cafe, 오브 더 데이
AD = re.compile(r"체험단|협찬|제공\s?받|원고료|서포터즈")


def names(shop):
    """The shop's name as its own words, spaces optional."""
    letters = re.sub(r"[^가-힣A-Za-z0-9]", "", shop["name"])
    return re.compile(r"(?<![가-힣A-Za-z0-9])" + r"[\s\W]*".join(map(re.escape, letters)) + PARTICLE, re.I)


def post(url):
    """One address per post, so the same one is not listed twice."""
    parts, query = urlsplit(url), parse_qs(urlsplit(url).query)
    if parts.netloc.endswith("blog.naver.com"):
        if "blogId" in query and "logNo" in query:
            return f"https://blog.naver.com/{query['blogId'][0]}/{query['logNo'][0]}"
        if re.fullmatch(r"/[\w-]+/\d+", parts.path):
            return f"https://blog.naver.com{parts.path}"
        return None
    return f"https://{parts.netloc}{parts.path}" if re.search(r"\.tistory\.com$|^brunch\.co\.kr$", parts.netloc) and len(parts.path) > 1 else None


def tidy(title):
    title = re.sub(r"\s*(?::|-|\|)\s*(?:네이버\s?블로그|티스토리)\s*$", "", html.unescape(title))
    return re.sub(r"\s+", " ", title).strip()


def score(shop, title):
    """Posts about this shop's seasonal menu first, then posts that say they are a visit."""
    menu = any(re.search(pattern, title) for key, pattern in RULES if key in shop["items"])
    return 2 * menu + bool(re.search(r"후기|내돈내산|솔직|방문|리뷰", title))


def cited(shops):
    found, said = collections.defaultdict(dict), collections.defaultdict(list)
    for path in answer_files():
        region = path.stem.split(".", 1)[1]
        here = [(s, names(s)) for s in shops if s["region"] == region]
        for response in json.loads(path.read_text(encoding="utf-8"))["responses"]:
            for line in response["response_text"].splitlines():
                head, _, rest = clean(line).lstrip("-*• ").partition(": ")
                if len(head) < 40 and not response["model_id"].endswith("naver-ai-mode"):
                    for shop, name in here:
                        if name.match(head):
                            said[f"{region}/{shop['place'] or shop['entity']}"] += re.split(r"(?<=[.!?])\s+", rest)
            if response["model_id"].endswith("naver-ai-mode"):
                for _, place, lines in sections(response["response_text"]):
                    said[f"{region}/{place}"] += lines
            for c in response["citations"]:
                url, title = post(c["url"]), tidy(c["title"] or "")
                if url and not AD.search(title) and not LIST.search(title):
                    for shop, name in here:
                        if name.search(title) and f"{region}/{shop['name']}" not in SKIP:
                            found[f"{region}/{shop['place'] or shop['entity']}"].setdefault(url, title)
    return found, said


def best(shop, lines):
    """The sentence that says most about the food; visitors' reviews first, short ones preferred."""
    used = {item["text"] for item in shop["items"].values()}
    lines = [re.sub(r"\s*\([^)]*\)(?=\.?$)", "", line).strip() for line in lines if line not in used]
    lines = [l for l in lines if FOOD.search(l) and TASTE.search(l) and not OTHER.search(l) and 12 < len(l) < 110 and l.endswith(".")]
    return max(lines, key=lambda l: (bool(SAID.search(l)), -len(l)), default=None)


def main():
    shops = json.loads((ROOT / "data/shops.json").read_text(encoding="utf-8"))["shops"]
    (found, said), out = cited(shops), {}
    for shop in shops:
        key = f"{shop['region']}/{shop['place'] or shop['entity']}"
        line = best(shop, said[key])
        posts = sorted((p for p in found.get(key, {}).items() if FOOD.search(p[1])), key=lambda p: -score(shop, p[1]))[:2]
        if posts or line:
            out[key] = {"posts": [{"title": title, "url": url} for url, title in posts], "said": line, "visit": bool(line and SAID.search(line))}
    (ROOT / "data/reviews.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("posts", sum(bool(r["posts"]) for r in out.values()), "said", sum(bool(r["said"]) for r in out.values()), "either", len(out), "of", len(shops))
    return shops, out


if __name__ == "__main__":
    main()
