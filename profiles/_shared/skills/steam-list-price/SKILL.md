---
name: steam-list-price
description: Steam 공식 상점 API로 한국 비할인 정가(initial) 확인. 브라우저 없이 터미널 한 줄
category: smartstore
---

# steam-list-price — Steam 한국 정가 확인

기준: `project.md` 2.2 (1차 기준은 **현재 할인가가 아닌 비할인 정가**).

> **모르는 부분은 공식 가이드를 먼저 확인한다.** [Steam 상점](https://store.steampowered.com). 결과가 상점 화면과 다르면 멈추고 사용자에게 알린다.

## 1. 방법 (API 우선 — 브라우저 쓰지 않는다)

```
curl -s "https://store.steampowered.com/api/appdetails?appids=<AppID>&cc=kr&filters=price_overview"
```

- 응답 `price_overview.currency`가 `KRW`인지 확인한다.
- **정가 = `initial` ÷ 100** (예: `3300000` → ₩33,000). 현재가는 `final` ÷ 100, 할인율 `discount_percent`.
- 1차 검증에는 `initial`만 쓴다. `final`은 참고로만 기록한다.
- **리뷰 수도 같이 본다(Z484, 2026-11-14 사용자 — Z467의 20개는 폐지)**: 정가로 통과해도 그 AppID의 Steam 리뷰가 **100개 이하면 1차 탈락**. 단 **DLC·업그레이드·에디션·팩은 리뷰 수와 상관없이 이 기준에서 제외**(리뷰가 적어도 탈락·'확인 필요' 아님). `ss-steam-reviews <AppID>`(공식 API, 모든 언어 합계). 리뷰 수를 못 읽으면 정가 판정 그대로 두고 보고에 '리뷰 수 모름'. 판정은 코드(discovery_scan·장부 매일 05:10)가 하므로 코드가 1차 통과로 기록한 DLC를 리뷰 수로 다시 '확인 필요'라 하지 않는다.
- 게임 이름·유형 확인이 필요하면 `...&cc=kr&l=korean&filters=basic` 로 따로 부른다(`name`, `type`=`game`/`dlc`). 응답의 키가 요청한 AppID와 다를 수 있으니 **응답의 첫 키**를 쓰고, 다르면 note에 적는다.
- `success=false`, `price_overview` 없음(무료·판매 중단·지역 판매 안 함): `steam_initial_krw=null`, note에 사유. 다른 에디션·본편 가격으로 대체하지 않는다.

## 2. AppID 찾기

- 외부 사이트 상품명·옛 장부 상품명으로 Steam 상점을 검색해 정확히 같은 게임·에디션·DLC의 AppID를 고른다(`https://store.steampowered.com/app/<AppID>/`).
- 에디션은 같은 AppID 안의 다른 패키지일 수 있다. 에디션 가격이 `price_overview`와 다르면 그 에디션은 `steam_initial_krw=null`로 두고 note에 "에디션 정가 확인 필요"라고 적는다(추정 금지).

## 3. 호출 예절

- 상품 사이에 1초 이상 간격. 같은 AppID를 하루에 여러 번 부르지 않는다(결과를 관측 기록에 남겨 재사용).

## 추가 규칙 (2026-09-27 사용자 결정)

- **도구 `ss-steam-price <AppID>`를 먼저 쓴다**(읽기만): API 정가, 상점 페이지의 **이행 영역별 가격**(본편·에디션·꾸러미), 판매 종료 여부를 한 번에 보여 준다.
- **에디션이 꾸러미(묶음)로만 팔리면 그 꾸러미 가격이 정가다.** 예: 사이버펑크 2077 얼티밋 에디션 = 꾸러미 `₩92,830`(−8%는 꾸러미 고정 할인이라 가격의 일부). 본편 가격(₩66,000)으로 대체하지 않는다. 한정 할인(종료 시각 표시)이 걸려 있으면 할인 전 가격을 쓴다. API에 가격이 없다는 이유만으로 "정가 없음" 처리하지 않는다.
- **Steam 판매 종료 = 삭제 대상**: 상점 페이지에 `is no longer available on the Steam store` / `더 이상 Steam 상점에서 이용할 수 없습니다`가 있거나 상점 페이지가 비어 있으면(`DELISTED=True`) 관측 기록에 `steam_delisted=true`, `steam_initial_krw=null`, `first_pass=UNKNOWN`, note `Steam 판매 종료 → 삭제 대상`. 업무 웹이 **삭제 후보**로 제안한다(스토어 삭제는 사용자 승인 뒤 플랫폼 담당).
