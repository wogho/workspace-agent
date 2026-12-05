---
name: naver-price-compare
description: 네이버 가격비교에서 경쟁사 최저가를 한글·영문으로 찾고 외부 사이트 가격과 비교하는 2차 검증
category: smartstore
---

# naver-price-compare — 네이버 경쟁 최저가 2차 검증

> **2026-11-06 사용자 결정(Z440) — 네이버 검색은 코드 한 곳에서만. Ava는 판정만 한다.**
> - 정기 비교·신규 후보 비교·가격 인상 재검증·오탐 신고 정정·판매 허용 AI 판단의 **네이버 검색은 코드가 상시 이어 돌며 한다**(검색 간격 10초, 하루 정해진 개수 없음). 코드가 검색어·근거 파일·후보표를 붙인 **판정 작업**을 보낸다 — 그 자료만으로 4절(제목 검증)·5절(계산은 ss-margin)대로 판정해 market 관측을 기록한다. 기록의 queries·candidate_evidence는 코드가 준 그대로 쓴다.
> - **`ss-naver-search`는 쓰지 않는다**(코드 2차가 켜져 있으면 도구가 `REFUSED`로 거절한다). 아래 2~3절의 검색 절차는 코드가 그대로 따른다 — Ava가 읽을 곳은 2절(검색어가 맞는지 확인)·4절·5절이다.
> - 사용자가 Slack에서 어떤 상품을 '지금 비교해 달라'고 하면 직접 검색하지 말고 **`ss-market-request <대상 키> "<이유>"`**로 코드에 맡긴다 → 코드가 다음 차례에 검색하고 판정 작업이 #ss-영업팀으로 온다. 사용자에게는 '코드가 검색 중이며 판정 작업으로 돌아온다'고 답한다.
> - **코드 비활성 대체 경로(CHG-048)**: 코드가 꺼졌음이 명확히 확인된 경우에만 01~06절의 직접 검색(`ss-naver-search`) 및 후보표 생성(`ss-market-candidates`) 대체 경로를 따른다. 코드가 활성 또는 상태 불명일 때 Ava는 직접 검색을 하지 않고 `market-code:` 후보만 `ss-market-judge`로 판정하며(Z463), 근거가 없으면 직접 검색 없이 누락으로 보고한다.
> - **2026-11-13 Z463 — 코드 재확인 판정(`market-code:` 작업)은 판정만 답한다.** 후보마다 `same|account|bypass|no: 사유`(4절 제목 검증)를 `ss-market-judge <작업 번호>`로 한 번에 보낸다. 관측 기록·순이익(ss-margin 그대로)·계정·NA·AA 포함 판정(위 기준 순서)·2차 판정은 코드가 만든다 — 이 작업에서는 관측 JSON을 직접 쓰지 않고 ss-margin·ss-market-candidates도 돌리지 않으며, 이 스킬은 4절만 보면 된다. 형식은 작업 지시문에 있다.

> **2026-10-03 사용자 결정 — 외부 사이트 상품만 파밍**(project.md Z102): 정기 관측·비교 대상은 외부 사이트가 외부 사이트인 상품뿐이다(업무 코어 `sales_due`가 고름). 외부 사이트·외부 사이트·외부 사이트·외부 사이트 상품은 사업 확장 때까지 관측하지 않는다(사용자가 따로 요청하면 예외). 정기 업무는 n8n 예약이 부른다: 상품 정보(Noah) 매시간 최대 10개, 시장비교(Ava) 2시간마다 최대 10개.

기준: `project.md` 2.3(경쟁사 최저가 > 외부 사이트 가격), 2.9(한글·영문 분리 검색, 저빈도), 0.6(2시간마다 최대 10개, 같은 상품 재검색 최소 8시간 — 상품별 주기는 Z149), Z29(Steam 외 플랫폼은 `키` 없이 플랫폼명), 사용자 지시(2026-09-25). 기록 형식은 `observe-offer-v1`(`record_type=market`).

> **모르는 부분은 공식 가이드를 먼저 확인한다.** [네이버 가격비교](https://search.shopping.naver.com), 스마트스토어 정책: [스마트스토어센터 도움말](https://help.sell.smartstore.naver.com/index.help). 가이드와 이 스킬이 다르면 멈추고 사용자에게 알린다.

## 목차 — 절별 파일(2026-11-13 분리 · 원문 그대로 옮김)

이 SKILL.md에는 위 머리말(공통 원칙)과 목차만 있다. **본문은 아래 절 파일에 있다 — 작업에 필요한 절 파일만 읽는다(전부 읽지 않는다).**
절 번호(예: '4절')는 그대로다. 경로는 전체 경로로 적었다.

| 절 | 파일 |
|---|---|
| 1. 대상 | `profiles/ss-sales-market/skills/naver-price-compare/sections/01-대상.md` |
| 2. 검색어 (사용자 규칙, 2026-10-08 개정: 항상 4번) | `profiles/ss-sales-market/skills/naver-price-compare/sections/02-검색어.md` |
| 3. 검색 방법 | `profiles/ss-sales-market/skills/naver-price-compare/sections/03-검색-방법.md` |
| 후보 순서 판정과 기록 검증 (CHG-009) | `profiles/ss-sales-market/skills/naver-price-compare/sections/03a-후보-순서-판정과-기록-검증.md` |
| 4. 결과 읽기와 제목 검증 (가장 중요) | `profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md` |
| 5. 판정 (사용자 결정 2026-09-26, project.md Z73 · 2026-09-27 하한 900원 Z78) | `profiles/ss-sales-market/skills/naver-price-compare/sections/05-판정.md` |
| 6. 기록과 보고 | `profiles/ss-sales-market/skills/naver-price-compare/sections/06-기록과-보고.md` |
| 오탐 신고 — 바로 정정(2026-10-10, project.md Z174 — COO 단계 없이) | `profiles/ss-sales-market/skills/naver-price-compare/sections/06a-오탐-신고.md` |
| 확대 검색 판정(2026-10-11 Z189 — 코드가 이미 검색함) | `profiles/ss-sales-market/skills/naver-price-compare/sections/06b-확대-검색-판정.md` |

### 작업별로 읽을 파일

| 작업 | 읽을 파일(이것만) |
|---|---|
| 코드 재확인 판정(작업 번호 `market-code:`) | `profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md` |
| 오탐 신고 정정·가격 인상 재검증·판매 허용 AI 판단(코드가 넘긴 rid 작업) | `profiles/ss-sales-market/skills/naver-price-compare/sections/03a-후보-순서-판정과-기록-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/05-판정.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/06-기록과-보고.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/06a-오탐-신고.md` |
| 확대 검색 판정(`widen:` 작업) | `profiles/ss-sales-market/skills/naver-price-compare/sections/06b-확대-검색-판정.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/05-판정.md` |
| 오탐 사례 회귀 시험(`regress:` 작업) | `profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/05-판정.md` |
| 코드 2차가 꺼져 직접 검색할 때만 | `profiles/ss-sales-market/skills/naver-price-compare/sections/01-대상.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/02-검색어.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/03-검색-방법.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/03a-후보-순서-판정과-기록-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/04-결과-읽기와-제목-검증.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/05-판정.md`<br>`profiles/ss-sales-market/skills/naver-price-compare/sections/06-기록과-보고.md` |
