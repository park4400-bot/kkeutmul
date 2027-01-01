# 끝물

제철 디저트를 언제까지 찾는지 최근 다섯 번의 철로 계산하고, 요즘 많이 찾는 순위와 AI 답변에 그 메뉴가 나온 동네 가게를 보여 주는 정적 사이트입니다.

출처: GenRank.com · 네이버 데이터랩 검색어트렌드

## 만들기

Python 3.10 이상이면 되고, 설치할 패키지는 없습니다.

    python src/build.py https://배포할-주소
    python -m http.server 8765 --directory docs

오늘 날짜에 따라 바뀌는 문구는 브라우저에서 다시 계산합니다. 주소 뒤에 `?date=2027-07-20`을 붙이면 그날의 화면을 볼 수 있습니다.

## 구조

- `src/desserts.py`: 다루는 디저트와 검색어 목록
- `src/trends.py`: 네이버 검색 추이를 받습니다. `rank`는 순위와 유행 디저트, `season`은 2016년부터의 주별 기록입니다. 키는 환경 변수 `NAVER_ID`, `NAVER_SECRET`이나 입력 창으로 받고 저장하지 않습니다.
- `src/season.py`: 해마다 시작, 정점, 식는 때를 계산해 `data/season.json`을, 최근 10년의 날짜별 평균을 내서 `data/curve.json`을 만듭니다.
- `src/genrank.py`: GenRank.com API에서 지역별 카페 질문의 최근 4주 답을 받습니다. 키는 환경 변수 `GENRANK_KEY`나 입력 창으로 받고 저장하지 않습니다.
- `src/shops.py`: 저장해 둔 GenRank.com 응답에서 가게와 메뉴 문장을 뽑아 `data/shops.json`을 만듭니다.
- `src/reviews.py`: 같은 응답에서 AI가 인용한 블로그 글의 제목과 주소, 방문자 평을 전한 문장을 뽑아 `data/reviews.json`을 만듭니다.
- `data/checked.json`: AI 답변 밖의 자료에서도 메뉴를 확인한 가게와 그 근거 주소입니다. 손으로 찾아 적었습니다.
- `src/korea.py`: 손으로 찍은 좌표로 시도 지도를 그려 `data/map.json`을 만듭니다. 경계는 대략의 모양입니다.
- `src/sprites.py`: 디저트 픽셀 그림을 코드로 그립니다.
- `src/build.py`: 위 자료로 `docs/`의 페이지를 만듭니다.
- `.github/workflows/daily.yml`: 매일 아침 순위를, 매주 한 번 가게 목록을 새로 받아 배포합니다. 저장소 비밀 값 `NAVER_ID`, `NAVER_SECRET`, `GENRANK_KEY`가 필요합니다. 수정본을 올릴 때는 네이버를 부르지 않고 마지막 순위를 다시 씁니다.

원본 응답과 API 키는 저장소에 없습니다. `shops.py`, `reviews.py`, `season.py`는 원본이 상위 폴더에 있을 때만 다시 실행할 수 있습니다. 원본은 `genrank.py`와 `trends.py season`으로 받습니다.

## 쓴 API

- GenRank.com API v2: `GET /regions`, `GET /questions/{slug}/results` (`places-cafes--{region}`, 75개 지역, 4주, 처음 약 300회, 그다음부터 새 주마다 77회)
- NAVER API HUB: `POST /search-trend/v1/search` (한 번 갱신에 18회)

## 도구와 남의 것

- 기획과 선택은 사람이 했고, 코드와 글, 픽셀 그림, 지도는 Claude Code와 대화하며 만들었습니다.
- 글꼴은 Google Fonts의 Do Hyeon과 IBM Plex Sans KR입니다.
- 만드는 법은 일반적인 방법을 이 사이트에 맞춰 짧게 쓴 것입니다.

## 한계

- 네이버 자료는 하루 단위라 순위는 어제까지의 결과입니다.
- 식는 때는 검색 기준이며 실제 판매 기간이 아닙니다.
- 가게와 메뉴는 최근 4주의 AI 답변에서 온 내용이라 틀리거나 바뀌었을 수 있습니다.
