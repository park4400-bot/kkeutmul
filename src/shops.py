"""Cut shops and their dessert sentences out of the saved GenRank.com answers.

Most cards come from "naver-ai-mode" answers: they give each shop its own
heading, a map link with a place id, and sentences about its menu. A shop that
only the other five AI services name is added when at least two of them do.
Input:  ../genrank-data/cafes/<week>.<region>.json  Output: data/shops.json
"""
import collections
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("GENRANK_DATA") or ROOT.parent / "genrank-data")
HEAD = re.compile(r"^#{3,4}\s+(.+?)\s*$", re.M)
PLACE = re.compile(r"\[([^\]]+)\]\(https?://(?:map|m\.place)\.naver\.com/(?:p/entry/)?place/(\d+)")
RULES = [  # (dessert key, pattern a menu phrase must match)
    ("meringue", r"머랭\s?롤"),
    ("strawberry", r"(?<!산)딸기"),
    ("bungeo", r"붕어빵|잉어빵"),
    ("hotteok", r"(?<!개)호떡(?!\s?(?:소금빵|베이글))"),
    ("sweetpotato", r"고구마(?!\s?튀김)"),
    ("bingsu", r"빙수"),
    ("fig", r"무화과"),
    ("bam", r"보늬밤|몽블랑|군밤|(?<![가-힣])밤\s?(?:라떼|케이크|식빵|티라미수|크림|바스크|타르트|파이)"),
    ("gyul", r"(?<![가-힣])(?:감)?귤\s?(?:모찌|찹쌀떡|케이크|타르트|라떼|파이|빙수)|통귤"),
    ("peach", r"복숭아(?!\s?(?:아이스티|에이드|티))"),
    ("watermelon", r"수박"),
    ("melon", r"멜론"),
    ("mugwort", r"(?<![가-힣])쑥\s?(?:라[떼테]|케이크|인절미|개떡|쿠키|크림|파운드|바스크|절미|버무리|떡|설기|절편)"),
    ("grapes", r"(?<![가-힣])포도(?!당|주|씨)|거봉(?!\s?녹차)|샤인\s?머스[캣켓]"),
    ("hobak", r"단호박(?!\s?(?:수프|스프|샐러드|죽))|(?:펌킨|펌프킨|호박)\s?(?:파이|스파이스|라[떼테]|케이크|타르트|치즈)"),
    ("mogwa", r"모과"),
    ("odi", r"(?<![가-힣])오디\s?(?:케이크|라떼|주스|잼|청|에이드|요거트|타르트|스무디)"),
    ("aengdu", r"앵두"),
    ("sanddalgi", r"산딸기"),
    ("choux", r"슈크림\s?라[떼테]"),
    ("vinchaud", r"뱅쇼"),
    ("patjuk", r"팥죽"),
    ("stollen", r"슈톨렌"),
    ("mango", r"망고(?!\s?(?:아이스티|에이드|티))"),
    ("hwachae", r"화채"),
    ("misugaru", r"미숫가루|미수가루"),
    ("hotchoco", r"핫\s?(?:초코|초콜릿|쵸코)|코코아"),
    ("steamedbun", r"찐빵|호빵"),
    ("eggbread", r"계란빵"),
    # sold all year
    ("dujjonku", r"두쫀쿠|두바이\s?쫀득"),
    ("dubai", r"두바이(?!\s?쫀득)"),
    ("tiramisu", r"티라미[수스]"),
    ("saltbread", r"소금빵"),
    ("eggtart", r"에그\s?타르트"),
    ("financier", r"휘낭시에"),
    ("croffle", r"크로플"),
    ("macaron", r"마카롱"),
    ("pudding", r"푸딩"),
    ("yakgwa", r"(?<!예)약과"),
    ("yogurtice", r"요거트\s?아이스크림"),
    ("gelato", r"젤라[또토]"),
    ("icecream", r"(?<!요거트)(?<!요거트\s)아이스크림"),
    ("sorbet", r"소르베|샤[베벳]트|셔벗"),
    ("affogato", r"아포가[토또]"),
    ("cheesecake", r"치즈\s?(?:케이크|케익)|바스크"),
    ("chococake", r"(?:초코|초콜릿)\s?(?:케이크|케익)|브라우니|(?<!뺑)(?<!뺑오)(?<!뺑\s오\s)쇼콜라(?!\s?라[떼테])"),
    ("carrotcake", r"당근\s?(?:케이크|케익)"),
    ("rollcake", r"(?<!머랭)(?<!머랭\s)롤\s?(?:케이크|케익)"),
    ("lemoncake", r"레몬\s?(?:케이크|타르트|마들렌|파운드|파이|쿠키|커드)"),
    ("cherrycake", r"체리\s?(?:케이크|타르트|파이|콕|쥬빌레|크림|라[떼테]|셔벗)"),
    ("berrycake", r"블루베리\s?(?:케이크|타르트|치즈|라[떼테]|파이|머핀|크럼블)"),
    ("corn", r"옥수수(?!\s?(?:차|튀김|전))"),
    ("applepie", r"애플\s?(?:파이|타르트|크럼블)|사과\s?(?:파이|타르트|케이크)"),
    ("greentea", r"말차|녹차\s?(?:케이크|라[떼테]|빙수|아이스크림|크림|롤)"),
    ("waffle", r"와플"),
    ("pancakes", r"팬케이크|수플레|핫케이크"),
    ("frenchtoast", r"프렌치\s?토스트"),
    ("crepe", r"크레페|크레이프"),
    ("donut", r"도넛|도너츠"),
    ("cookies", r"(?<!쫀득\s)(?<!쫀득)쿠키"),
    ("deli", r"국화빵|델리만쥬|땅콩빵|오방떡"),
    ("tanghulu", r"탕후루"),
    ("ade", r"에이드"),
    ("icedtea", r"아이스티|아샷추"),
    ("smoothie", r"스무디"),
    ("milktea", r"밀크티"),
    ("ube", r"(?<![가-힣])우베"),
    ("fruitmochi", r"(?:과일|딸기|귤|포도|무화과|샤인머스캣)\s?(?:찹쌀떡|모찌)"),
    ("pizzaseolgi", r"피자\s?설기"),
    ("blossom", r"벚꽃\s?(?:라[떼테]|케이크|에이드)"),
    ("buttertteok", r"버터떡"),
    ("changeok", r"호박\s?인절미(?!\s?(?:치즈|케이크|라[떼테]))"),
    ("yangzhi", r"양[즈지][깐감][루로]"),
    ("ricecake", r"인절미|찹쌀떡|모찌(?!모찌)(?<!모찌모찌)|(?<![가-힣])떡(?!볶이|갈비)"),
    ("cookie", r"마들렌|까눌레|스콘|구움\s?과자"),
    ("othercake", r"(?<!팬)(?<!핫)(?:케이크|케익)|타르트|갸또"),
    ("bread", r"크루아상|크로와상|바게트|베이글|식빵|크림빵|단팥빵|치아바타|깜빠뉴|페이스트리|패스츄리|빵"),
]
DRINKS = {"ade", "icedtea", "smoothie", "milktea"}  # shown on a card, but not enough to call a shop a dessert shop
REST = ("cookie", "othercake", "bread")  # only for shops where nothing more exact was found
JUNK = re.compile(r"\d:\d\d|평점|★|다이닝코드|리뷰\)|확인하|확인이|https?|\.(?:com|kr)")
# Fruit and vegetables also turn up in meals, and some menus are named only to say they are over.
PRODUCE = {"strawberry", "fig", "hobak", "sweetpotato", "peach", "mango", "melon", "watermelon", "grapes", "corn"}
MEAL = re.compile(r"[가-힣]{0,2}\s?(?:[가-힣]{1,5}\s)?(?:파스타|샌드위치|잠봉|부라타(?!\s?크로플)|프로슈토|리조또|피자|샐러드|(?:크림)?[수스]프(?![가-힣]))")
OVER = re.compile(r"[^,.]{0,25}(?:시즌 종료|품절|단종|판매 종료|판매하지 않)")
# Big chains are left out: they are in every neighbourhood. Small brands with a few branches stay.
CHAINS = re.compile(r"(?:스타벅스|투썸|이디야|메가\s?(?:MGC)?\s?커피|컴포즈|빽다방|할리스|커피빈|파스쿠[찌치]|엔제리너스|폴\s?바셋|파리바게[뜨트]|파리크라상|뚜레쥬르|던킨|배스킨|설빙|공차|크리스피크림|탐앤탐스|카페베네|더벤티|매머드|드롭탑|요거프레소|쥬씨|커피베이|백억커피|와플대학|디저트39|빌리엔젤|본죽)", re.I)
PERIOD = re.compile(r"\d{1,2}월\s?(?:부터|~|-|–)\s?\d{1,2}월(?:까지)?|\d{1,2}월\s?한정")


def answer_files():
    """The saved answers of the newest four weeks, newest first."""
    files = sorted((RAW / "cafes").glob("20??-??-??.*.json"), reverse=True)
    weeks = sorted({f.name[:10] for f in files})[-4:]
    return [f for f in files if f.name[:10] in weeks]


def clean(text):
    text = re.sub(r"\[([^\]]+)\]\(https?://[^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\[\d+(?:,\s*\d+)*\]", "", text)
    return re.sub(r"\s+", " ", text.replace("**", "").replace("\\~", "~")).strip()


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean(text)) if s.strip()]


def sections(answer):
    marks = list(HEAD.finditer(answer))
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(answer)
        body = answer[mark.end():end].split("누구와 함께 가시나요")[0]
        body = re.split(r"^\[\d+\]\s*\[", body, flags=re.M)[0]
        places = dict((number, name) for name, number in PLACE.findall(body))
        if len(places) == 1:  # with several shops in one section, a menu cannot be tied to one of them
            number, name = places.popitem()
            text = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith("- ["))
            yield clean(name), number, sentences(text)


def sells(key, pattern, sentence):
    """Does the sentence name this dessert as something on the menu?"""
    return any(not OVER.match(sentence, m.end()) and not (key in PRODUCE and MEAL.match(sentence, m.end())) for m in re.finditer(pattern, sentence))


def take(shop, lines, week):
    """Keep the first sentence about each dessert and every week it was named."""
    for key, pattern in RULES:
        if key not in shop["items"] and key in REST and any(k not in REST and k not in DRINKS for k in shop["items"]):
            continue
        hits = [s for s in lines if sells(key, pattern, s)]
        if key == "strawberry":  # leave meringue roll sentences to their own key
            hits = [s for s in hits if re.search(pattern, re.sub(r"딸기[^,.]{0,8}머랭\s?롤", "", s))]
        if hits and key in shop["items"]:
            shop["items"][key]["weeks"] = sorted({*shop["items"][key]["weeks"], week})
        elif hits:
            period = PERIOD.search(hits[0])
            shop["items"][key] = {"text": hits[0], "week": week, "weeks": [week], "period": period.group(0) if period else None}


def main():
    shops, others, named = {}, {}, collections.defaultdict(set)
    answers = collections.Counter()
    for path in answer_files():
        week, region = path.stem.split(".", 1)
        for response in json.loads(path.read_text(encoding="utf-8"))["responses"]:
            model = response["model_id"]
            answers["all"] += 1
            text = clean(response["response_text"])
            if "딸기" in text:
                answers["berry"] += 1
                if any(PERIOD.search(s) and "딸기" in s for s in sentences(response["response_text"])):
                    answers["berry_period"] += 1
            entities = {e["name"]: e for e in response["entities"]}
            for entity in response["entities"]:
                named[entity["id"]].add(model)
            if model.endswith("naver-ai-mode"):
                for name, place, lines in sections(response["response_text"]):
                    shop = shops.setdefault((region, place), {
                        "region": region, "place": place, "name": name, "entity": None, "slug": None, "items": {}})
                    if name in entities and not shop["entity"]:
                        shop["entity"], shop["slug"] = entities[name]["id"], entities[name]["slug"]
                    take(shop, lines, week)
                continue
            for line in response["response_text"].splitlines():  # "- shop: what it sells"
                head, _, rest = clean(line).lstrip("-*• ").partition(": ")
                for name, entity in entities.items():
                    if rest and head.startswith(name) and len(head) < len(name) + 14:
                        shop = others.setdefault((region, entity["id"]), {
                            "region": region, "place": None, "name": name, "entity": entity["id"], "slug": entity["slug"], "items": {}})
                        lines = [re.sub(r"\s*\([^()]*\)(?=\.?$)", "", s) for s in re.split(r"(?<=[.!?])\s+", rest)]
                        take(shop, [s for s in lines if 8 < len(s) < 160 and s[-1] in ".!?" and not JUNK.search(s)], week)
    letters = lambda name: re.sub(r"[^가-힣a-z0-9]", "", name.lower())
    known = {(s["region"], letters(s["name"])) for s in shops.values()} | {(s["region"], s["entity"]) for s in shops.values()}
    twin = lambda shop: any(n and r == shop["region"] and min(len(n), len(letters(shop["name"]))) > 2 and (n in letters(shop["name"]) or letters(shop["name"]) in n)
                            for r, n in known)  # the same shop with or without its branch name
    for shop in others.values():  # no map address: believe it only if two AIs name the shop
        if len(named[shop["entity"]]) > 1 and not twin(shop) and (shop["region"], shop["entity"]) not in known:
            known.add((shop["region"], letters(shop["name"])))
            shops[shop["region"], shop["entity"]] = shop
    out, spots = [], collections.defaultdict(list)
    for shop in shops.values():
        if CHAINS.match(shop["name"]):
            continue
        if shop["region"].startswith("seoul-") and "부산" in shop["name"]:  # 강서 is a district of both cities
            shop["region"] = "busan"
        spots[shop["place"] or shop["entity"]].append(shop)
    for same in spots.values():  # a shop named for a city and for one of its districts: once, in the district
        shop = max(same, key=lambda s: len(s["region"]))
        for other in same:
            for key, item in other["items"].items():
                mine = shop["items"].setdefault(key, item)
                mine["weeks"] = sorted({*mine["weeks"], *item["weeks"]})
        if set(shop["items"]) - DRINKS:
            if set(shop["items"]) - DRINKS - set(REST):
                shop["items"] = {k: v for k, v in shop["items"].items() if k not in REST}
            shop["ais"] = len(named.get(shop["entity"], ())) or 1
            out.append(shop)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/shops.json").write_text(json.dumps({"answers": answers, "shops": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(answers, "shops", len(shops), "with dessert", len(out), "without map address", sum(not s["place"] for s in out))


if __name__ == "__main__":
    main()
