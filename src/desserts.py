"""Every dessert the site follows: key -> (page address, name, search words).

One entry per main ingredient. Desserts bought for a single day (White Day, Pepero Day ...) are left out.
"""
SEASONAL = {
    "strawberry": ("strawberry", "딸기 디저트", ["딸기케이크", "딸기 케이크", "딸기생크림케이크", "생딸기케이크", "딸기디저트", "딸기 디저트", "딸기카페", "딸기타르트", "딸기라떼", "딸기모찌", "딸기찹쌀떡", "딸기뷔페", "딸기 뷔페", "호텔딸기뷔페"]),
    "bungeo": ("bungeoppang", "붕어빵", ["붕어빵", "붕어빵파는곳", "잉어빵"]),
    "hotteok": ("hotteok", "호떡", ["호떡", "씨앗호떡"]),
    "sweetpotato": ("sweet-potato", "고구마 디저트", ["군고구마", "군고구마파는곳", "고구마맛탕", "고구마빠스", "고구마스틱", "고구마케이크", "고구마라떼", "고구마디저트", "고구마빵"]),
    "stollen": ("stollen", "슈톨렌", ["슈톨렌", "슈톨렌맛집"]),
    "patjuk": ("red-bean-porridge", "팥죽", ["팥죽", "단팥죽", "팥죽맛집"]),
    "vinchaud": ("vin-chaud", "뱅쇼", ["뱅쇼"]),
    "gyul": ("tangerine", "귤 디저트", ["귤케이크", "귤타르트", "귤모찌", "귤찹쌀떡", "귤디저트"]),
    "choux": ("choux-cream-latte", "슈크림 라떼", ["슈크림라떼", "슈크림 라떼"]),
    "hwajeon": ("hwajeon", "화전", ["화전", "진달래화전", "화전만들기"]),
    "mugwort": ("mugwort", "쑥 디저트", ["쑥라떼", "쑥케이크", "쑥디저트", "쑥인절미", "쑥개떡", "쑥버무리", "쑥떡", "쑥설기", "쑥절편"]),
    "blossom": ("cherry-blossom", "벚꽃 디저트", ["벚꽃라떼", "벚꽃케이크", "벚꽃디저트", "벚꽃에이드"]),
    "odi": ("mulberry", "오디 디저트", ["오디케이크", "오디라떼", "오디주스", "오디잼", "오디청"]),
    "aengdu": ("korean-cherry", "앵두 디저트", ["앵두청", "앵두잼", "앵두화채", "앵두편"]),
    "sanddalgi": ("raspberry", "산딸기 디저트", ["산딸기케이크", "산딸기타르트", "산딸기디저트", "산딸기잼"]),
    "bingsu": ("bingsu", "빙수", ["빙수", "팥빙수", "망고빙수", "빙수맛집"]),
    "peach": ("peach", "복숭아 디저트", ["복숭아케이크", "복숭아디저트", "복숭아빙수"]),
    "watermelon": ("watermelon", "수박 디저트", ["수박주스", "수박화채", "수박빙수", "수박케이크"]),
    "melon": ("melon", "멜론 디저트", ["멜론빙수", "멜론케이크", "멜론디저트"]),
    "fig": ("fig", "무화과 디저트", ["무화과케이크", "무화과타르트", "무화과디저트"]),
    "grapes": ("grape", "포도 디저트", ["포도케이크", "포도타르트", "거봉케이크", "포도디저트", "포도잼", "샤인머스캣케이크", "샤인머스캣타르트", "샤인머스캣디저트", "샤인머스캣빙수"]),
    "hobak": ("pumpkin", "호박 디저트", ["단호박케이크", "단호박라떼", "호박파이", "단호박디저트", "펌킨스파이스라떼", "펌킨스파이스"]),
    "mogwa": ("quince-tea", "모과차", ["모과차", "모과청"]),
    "bam": ("chestnut", "밤 디저트", ["몽블랑케이크", "보늬밤", "밤라떼", "밤케이크", "밤식빵", "군밤", "군밤파는곳", "알밤", "찐밤", "밤조림", "보늬밤만들기", "밤잼"]),
    "mango": ("mango", "망고 디저트", ["망고케이크", "애플망고빙수", "망고디저트", "망고푸딩", "망고타르트"]),
    "hwachae": ("hwachae", "화채", ["화채", "과일화채", "화채만들기"]),
    "misugaru": ("misugaru", "미숫가루", ["미숫가루", "미숫가루라떼"]),
    "hotchoco": ("hot-chocolate", "핫초코", ["핫초코", "핫초콜릿", "코코아", "핫초코맛집"]),
    "steamedbun": ("steamed-bun", "찐빵·호빵", ["찐빵", "호빵", "찐빵맛집"]),
    "eggbread": ("egg-bread", "계란빵", ["계란빵", "계란빵파는곳"]),
}
# Everyday menus among them, also listed by how much more they are searched in a season.
EVERYDAY = ("mango", "hwachae", "misugaru", "hotchoco", "steamedbun", "eggbread")
# Fads: within the last year and a half, one week had at least 5 times the searches of any week before that.
FADS = {
    "meringue": ("meringue-roll", "머랭롤", ["머랭롤", "딸기머랭롤", "생딸기머랭롤"]),
    "fruitmochi": ("fruit-mochi", "과일 찹쌀떡", ["과일찹쌀떡", "과일모찌", "딸기모찌", "딸기찹쌀떡", "한정선", "한정선찹쌀떡"]),
    "pizzaseolgi": ("pizza-seolgi", "피자설기", ["피자설기", "피자떡", "피자절편"]),
    "ube": ("ube", "우베 디저트", ["우베", "우베디저트", "우베케이크", "우베라떼"]),
    "yangzhi": ("yangzhi-ganlu", "양즈깐루", ["양즈깐루", "양지감로"]),
    "changeok": ("pumpkin-injeolmi", "호박인절미", ["창억떡", "호박인절미", "떡지순례"]),
    "buttertteok": ("butter-tteok", "버터떡", ["버터떡", "상하이버터떡"]),
    "dujjonku": ("dujjonku", "두쫀쿠", ["두쫀쿠", "두바이쫀득쿠키"]),
}
# Not ranked: fads have their own section and "화전" is also a place name.
UNRANKED = {"hwajeon", *FADS}
# No yearly season of their own: searched all year, or too new. Some still rise a little in one season, see lift() in season.py.
ALWAYS = {
    "gelato": ("gelato", "젤라또", ["젤라또", "젤라또맛집"]),
    "dubai": ("dubai-chocolate", "두바이 초콜릿", ["두바이초콜릿", "두바이 초콜릿"]),
    "tiramisu": ("tiramisu", "티라미수", ["티라미수", "티라미수맛집"]),
    "saltbread": ("salt-bread", "소금빵", ["소금빵", "소금빵맛집"]),
    "macaron": ("macaron", "마카롱", ["마카롱", "마카롱맛집"]),
    "eggtart": ("egg-tart", "에그타르트", ["에그타르트", "에그타르트맛집"]),
    "financier": ("financier", "휘낭시에", ["휘낭시에", "휘낭시에맛집"]),
    "croffle": ("croffle", "크로플", ["크로플", "크로플맛집"]),
    "pudding": ("pudding", "푸딩", ["푸딩", "커스터드푸딩", "푸딩맛집"]),
    "yakgwa": ("yakgwa", "약과", ["약과", "약과맛집", "약과쿠키"]),
    "tanghulu": ("tanghulu", "탕후루", ["탕후루", "탕후루맛집"]),
    "icecream": ("ice-cream", "아이스크림", ["아이스크림", "아이스크림맛집", "수제아이스크림", "아이스크림가게"]),
    "yogurtice": ("yogurt-ice-cream", "요거트 아이스크림", ["요거트아이스크림", "요거트아이스크림맛집", "요아정"]),
    "sorbet": ("sorbet", "샤베트", ["소르베", "샤베트", "셔벗", "레몬샤베트"]),
    "affogato": ("affogato", "아포가토", ["아포가토", "아포가토맛집"]),
    "smoothie": ("smoothie", "스무디", ["스무디", "과일스무디", "망고스무디", "딸기스무디"]),
    "ade": ("ade", "에이드", ["에이드", "레몬에이드", "자몽에이드", "청포도에이드", "수제에이드"]),
    "icedtea": ("iced-tea", "아이스티", ["아이스티", "복숭아아이스티", "아샷추"]),
    "milktea": ("milk-tea", "밀크티", ["밀크티", "밀크티맛집", "버블티"]),
    "corn": ("corn", "옥수수 디저트", ["초당옥수수케이크", "초당옥수수디저트", "옥수수케이크", "초당옥수수라떼", "옥수수아이스크림"]),
    "cherrycake": ("cherry", "체리 디저트", ["체리케이크", "체리타르트", "체리디저트", "체리파이"]),
    "berrycake": ("blueberry", "블루베리 디저트", ["블루베리케이크", "블루베리타르트", "블루베리디저트", "블루베리라떼"]),
    "lemoncake": ("lemon", "레몬 디저트", ["레몬케이크", "레몬타르트", "레몬마들렌", "레몬디저트", "레몬파운드"]),
    "greentea": ("matcha", "말차 디저트", ["말차케이크", "말차라떼", "말차디저트", "녹차케이크", "말차맛집"]),
    "waffle": ("waffle", "와플", ["와플", "와플맛집", "크로플와플"]),
    "pancakes": ("pancake", "팬케이크", ["팬케이크", "수플레팬케이크", "팬케이크맛집", "핫케이크"]),
    "frenchtoast": ("french-toast", "프렌치토스트", ["프렌치토스트", "프렌치토스트맛집"]),
    "crepe": ("crepe", "크레페", ["크레페", "크레페맛집", "크레이프케이크"]),
    "donut": ("donut", "도넛", ["도넛", "도넛맛집", "도너츠"]),
    "cookies": ("cookie", "쿠키", ["쿠키", "쿠키맛집", "르뱅쿠키"]),
    "applepie": ("apple-pie", "애플파이", ["애플파이", "애플파이맛집", "사과파이", "사과케이크", "사과타르트"]),
    "deli": ("street-bread", "국화빵·델리만쥬", ["델리만쥬", "국화빵", "오방떡", "땅콩빵"]),
    "cheesecake": ("cheesecake", "치즈케이크", ["치즈케이크", "바스크치즈케이크", "치즈케이크맛집"]),
    "chococake": ("chocolate-cake", "초코케이크", ["초코케이크", "초콜릿케이크", "브라우니", "가토쇼콜라"]),
    "carrotcake": ("carrot-cake", "당근케이크", ["당근케이크", "당근케이크맛집"]),
    "rollcake": ("roll-cake", "롤케이크", ["롤케이크", "롤케이크맛집"]),
}
# Searched all year, so far mostly for one big wave: a season read from them would be that wave.
WAVES = {"dubai", "tanghulu"}
ALL = {**SEASONAL, **FADS, **ALWAYS}
# Snacks that cafes rarely sell: where to get them, the main way first, and the word to look for. Sorted by hand, not from data.
WAYS = {
    "bungeo": ("붕어빵", ["street"]), "hotteok": ("호떡", ["street"]), "eggbread": ("계란빵", ["street"]), "deli": ("국화빵", ["street"]),
    "tanghulu": ("탕후루", ["cafe"]), "steamedbun": ("찐빵", ["store", "cafe"]), "sweetpotato": ("군고구마", ["cafe", "street", "store", "home"]),
    "icecream": ("아이스크림", ["cafe", "store"]), "hwachae": ("화채", ["home"]), "misugaru": ("미숫가루", ["home"]), "hotchoco": ("핫초코", ["home", "store"]),
    "mogwa": ("모과차", ["home"]), "odi": ("오디청", ["home"]), "aengdu": ("앵두청", ["home"]), "hwajeon": ("화전", ["home"]),
}
# The names of these snacks in the filter of web.threedollars.co.kr, whose address takes no filter. 찐빵 is not in it.
STALLS = {"bungeo": ["붕어빵"], "hotteok": ["호떡"], "eggbread": ["계란빵"], "sweetpotato": ["군고구마"], "deli": ["국화빵", "델리만쥬", "땅콩빵"]}
# When no AI answer names a shop for a dessert: the closest dessert that shops do sell, and another word worth a map search.
NEXT = {"yogurtice": ("icecream", "요아정"), "yangzhi": ("mango", ""), "hwachae": ("bingsu", ""), "cherrycake": ("othercake", ""), "pizzaseolgi": ("ricecake", ""), "blossom": ("strawberry", ""), "changeok": ("ricecake", "창억떡"), "tanghulu": ("", "왕가탕후루")}
# What a visitor should know before looking for a shop.
NOTES = {"tanghulu": "유행이 지난 뒤 문을 닫은 전문점이 많습니다. 지도에서 지금 영업하는지 꼭 확인하세요.",
         "choux": "스타벅스가 봄에 한정으로 내온 메뉴로 잘 알려져 있습니다. 검색도 그 무렵에 오릅니다."}
RECIPES = {  # written for this site: (finished menu, what it is, ingredients, steps)
    "hwachae": ("수박 화채", "썬 수박과 과일을 우유와 사이다에 띄워 차게 떠먹는 디저트입니다.", "두 사람분: 수박 4컵, 다른 과일 1컵, 사이다 200mL, 우유 200mL, 연유 2큰술, 얼음",
                ["수박과 과일을 한입 크기로 썹니다.", "큰 그릇에 우유와 연유를 넣고 섞습니다.", "과일과 얼음을 넣고, 먹기 직전에 사이다를 붓습니다."]),
    "misugaru": ("미숫가루 라떼", "볶은 곡물 가루를 우유에 타서 차게 마시는 고소한 음료입니다.", "한 잔: 미숫가루 3큰술, 우유 250mL, 꿀이나 설탕 1큰술, 얼음",
                 ["우유를 조금만 붓고 미숫가루와 꿀을 먼저 개어 덩어리를 풉니다.", "남은 우유를 붓고 잘 저은 뒤 얼음을 넣습니다."]),
    "hotchoco": ("핫초코", "코코아 가루와 초콜릿을 우유에 녹여 따뜻하게 마시는 음료입니다.", "한 잔: 우유 200mL, 무가당 코코아 가루 1큰술, 설탕 1큰술, 초콜릿 20g",
                 ["코코아 가루와 설탕에 우유 2큰술을 넣고 갭니다.", "냄비에 남은 우유와 함께 넣고, 끓어오르지 않게 약한 불로 데웁니다.", "불을 끄고 초콜릿을 넣어 녹을 때까지 젓습니다."]),
    "mogwa": ("모과차", "모과를 설탕에 재워 모과청을 만든 뒤, 뜨거운 물에 타서 마시는 차입니다. 청이 익는 데 2주쯤 걸립니다.", "모과와 설탕을 같은 무게로, 끓는 물로 소독해 말린 유리병",
              ["모과를 깨끗이 씻어 물기를 닦고, 씨를 뺀 뒤 얇게 채 썹니다.", "설탕과 버무려 병에 담고, 맨 위를 설탕으로 덮습니다.", "설탕이 녹으면 냉장고에서 2주쯤 둡니다. 여기까지가 모과청입니다.", "컵에 모과청 2큰술을 넣고 뜨거운 물 200mL를 부으면 모과차 한 잔이 됩니다."]),
    "odi": ("오디 라떼", "오디(뽕나무 열매)를 설탕에 재워 오디청을 만든 뒤, 찬 우유에 타서 마시는 보랏빛 음료입니다. 청이 익는 데 1주쯤 걸립니다.", "오디와 설탕을 같은 무게로, 끓는 물로 소독해 말린 유리병, 한 잔에 우유 200mL와 얼음",
            ["오디를 살살 씻어 물기를 완전히 말립니다.", "설탕과 번갈아 병에 담고, 맨 위를 설탕으로 덮습니다.", "설탕이 녹으면 냉장고에서 1주쯤 둡니다. 여기까지가 오디청입니다.", "컵에 오디청 3큰술과 얼음을 넣고 우유를 부으면 오디 라떼 한 잔이 됩니다. 우유 대신 탄산수를 부으면 오디 에이드입니다."]),
    "aengdu": ("앵두 에이드", "앵두를 설탕에 재워 앵두청을 만든 뒤, 탄산수에 타서 마시는 새콤한 음료입니다. 청이 익는 데 1주쯤 걸립니다.", "앵두와 설탕을 같은 무게로(씨를 뺀 무게), 끓는 물로 소독해 말린 유리병, 한 잔에 탄산수 200mL와 얼음",
               ["앵두를 씻어 물기를 말리고 씨를 뺍니다. 씨는 깨물거나 갈지 마세요.", "설탕과 번갈아 병에 담고, 맨 위를 설탕으로 덮습니다.", "설탕이 녹으면 냉장고에서 1주쯤 둡니다. 여기까지가 앵두청입니다.", "컵에 앵두청 3큰술과 얼음을 넣고 탄산수를 부으면 앵두 에이드 한 잔이 됩니다."]),
    "hwajeon": ("화전", "찹쌀 반죽에 먹는 꽃을 올려 지지고 꿀을 뿌려 먹는 떡입니다.", "찹쌀가루 2컵, 소금 조금, 뜨거운 물, 먹는 꽃, 식용유, 꿀",
                ["찹쌀가루와 소금에 뜨거운 물을 조금씩 넣으며 말랑하게 반죽합니다.", "동글납작하게 빚어 약한 불에서 한 면을 익힙니다.", "뒤집어 꽃을 올리고 아래 면까지 익힌 뒤 꿀을 뿌립니다.",
                 "꽃은 식용으로 파는 것만 씁니다. 진달래와 닮은 철쭉은 독이 있으니 직접 따서 쓰지 마세요."]),
    "sweetpotato": ("군고구마", "고구마를 통째로 구워 껍질을 벗겨 먹는 간식입니다.", "고구마 3~4개(주먹보다 작은 것)", ["고구마를 씻어 물기를 닦습니다.", "에어프라이어 180도에서 30~40분 굽고, 중간에 한 번 뒤집습니다.", "젓가락이 부드럽게 들어가면 다 익은 것입니다."]),
}
ANCHOR = "tiramisu"  # searched all year; in every ranking request so the scales can be joined
