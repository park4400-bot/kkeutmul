"""Region slug -> (group, label, latitude, longitude). Points are rough district centres."""
_T = """
서울|seoul-gangnam 강남 37.517 127.047|seoul-gangdong 강동 37.530 127.124|seoul-gangbuk 강북 37.640 127.026|seoul-gangseo 강서 37.551 126.850|seoul-gwanak 관악 37.478 126.952|seoul-gwangjin 광진 37.538 127.082|seoul-guro 구로 37.495 126.888|seoul-geumcheon 금천 37.457 126.895|seoul-nowon 노원 37.654 127.056|seoul-dobong 도봉 37.669 127.047|seoul-dongdaemun 동대문구 37.574 127.040|seoul-dongjak 동작 37.512 126.940|seoul-mapo 마포 37.560 126.908|seoul-seodaemun 서대문 37.579 126.937|seoul-seocho 서초 37.484 127.033|seoul-seongdong 성동 37.550 127.045|seoul-seongbuk 성북 37.589 127.017|seoul-songpa 송파 37.515 127.106|seoul-yangcheon 양천 37.517 126.867|seoul-yeongdeungpo 영등포 37.526 126.896|seoul-yongsan 용산 37.532 126.990|seoul-eunpyeong 은평 37.603 126.929|seoul-jongno 종로 37.573 126.979|seoul-jung 중구 37.564 126.998|seoul-jungnang 중랑 37.606 127.093
경기·인천|gg-ilsan 고양 37.658 126.832|gg-gwangmyeong 광명 37.479 126.865|gg-guri 구리 37.594 127.130|gg-gunpo 군포 37.362 126.935|gg-gimpo 김포 37.615 126.716|gg-namyangju 남양주 37.636 127.217|gg-bucheon 부천 37.503 126.766|gg-bundang 분당 37.383 127.119|gg-suwon 수원 37.263 127.029|gg-siheung 시흥 37.380 126.803|gg-ansan 안산 37.322 126.831|gg-anyang 안양 37.394 126.957|gg-yongin 용인 37.241 127.178|gg-uijeongbu 의정부 37.738 127.034|gg-paju 파주 37.760 126.780|gg-pyeongtaek 평택 36.992 127.113|gg-hanam 하남 37.539 127.215|gg-dongtan 화성 37.200 126.831|incheon 인천 37.456 126.705|incheon-bupyeong 부평 37.507 126.722|incheon-songdo 송도 37.410 126.678
강원·충청|gangneung 강릉 37.752 128.876|wonju 원주 37.342 127.920|chuncheon 춘천 37.881 127.730|daejeon 대전 36.350 127.385|daejeon-dunsan 대전_둔산 36.355 127.384|sejong 세종 36.480 127.289|asan 아산 36.790 127.002|cheonan 천안 36.815 127.114|cheongju 청주 36.642 127.489
부산·경상|busan 부산 35.180 129.075|busan-seomyeon 부산_서면 35.163 129.053|busan-haeundae 해운대 35.163 129.164|ulsan 울산 35.539 129.311|daegu 대구 35.871 128.602|daegu-suseong 대구_수성 35.858 128.631|gumi 구미 36.120 128.344|gimhae 김해 35.229 128.889|yangsan 양산 35.335 129.037|jinju 진주 35.180 128.108|changwon 창원 35.228 128.682|pohang 포항 36.019 129.343
전라·제주|gwangju 광주 35.160 126.852|gwangju-sangmu 광주_상무 35.152 126.849|mokpo 목포 34.812 126.392|suncheon 순천 34.951 127.487|yeosu 여수 34.760 127.662|iksan 익산 35.948 126.958|jeonju 전주 35.824 127.148|jeju 제주 33.499 126.531
"""
REGIONS = {}
for _line in _T.strip().splitlines():
    _group, *_rows = _line.split("|")
    for _row in _rows:
        _slug, _label, _lat, _lng = _row.split(" ")
        REGIONS[_slug] = (_group, _label.replace("_", " "), float(_lat), float(_lng))
