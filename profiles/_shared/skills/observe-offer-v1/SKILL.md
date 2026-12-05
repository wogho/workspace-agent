---
name: observe-offer-v1
description: 외부 사이트·Steam·네이버 경쟁가 관측의 공통 기록 형식(영업 2인·이행 공용). 관측을 남길 때 반드시 따름
category: smartstore
---

# observe-offer-v1 — 가격 관측 공통 계약

> **2026-10-03 사용자 결정 — 외부 사이트 상품만 파밍**(project.md Z102): 정기 관측·비교 대상은 외부 사이트가 외부 사이트인 상품뿐이다(업무 코어 `sales_due`가 고름). 외부 사이트·외부 사이트·외부 사이트·외부 사이트 상품은 사업 확장 때까지 관측하지 않는다(사용자가 따로 요청하면 예외). 정기 업무는 n8n 예약이 부른다: 상품 정보(Noah) 매시간 최대 10개, 시장비교(Ava) 2시간마다 최대 10개.

> 2026-09-27 사용자 결정(project.md Z78): 예상 순이익 하한은 **900원**(이전 1,000원). 경쟁 상품이 없을 때 목표 순이익은 1,000원 유지. 계산 정책 `margin-v1.3-2026-09-27`.

기준: `project.md` 2.2(Steam 40%), 2.6.1(영업·이행 공통 가격 확인과 계산 계약), 2.4(순이익 정의).

> **모르는 부분은 공식 가이드를 먼저 확인한다.** Steam: [Steam 상점](https://store.steampowered.com). 외부 사이트는 각 `origin-*` 스킬. 가이드와 이 스킬이 다르면 멈추고 사용자에게 알린다.

## 목차 — 절별 파일(2026-11-13 분리 · 원문 그대로 옮김)

이 SKILL.md에는 위 머리말(공통 원칙)과 목차만 있다. **본문은 아래 절 파일에 있다 — 작업에 필요한 절 파일만 읽는다(전부 읽지 않는다).**
절 번호(예: '4절')는 그대로다. 경로는 전체 경로로 적었다.

| 절 | 파일 |
|---|---|
| 1. 원칙 | `profiles/_shared/skills/observe-offer-v1/sections/01-원칙.md` |
| 2. 기록 위치 (업무 웹 DB가 생길 때까지) | `profiles/_shared/skills/observe-offer-v1/sections/02-기록-위치.md` |
| 3. 필드 | `profiles/_shared/skills/observe-offer-v1/sections/03-필드.md` |
| 3-1. 시장비교(record_type=market) 추가 필드 | `profiles/_shared/skills/observe-offer-v1/sections/03.1-시장비교.md` |
| 4. 판정과 다음 조치 (사용자 결정 2026-09-25) | `profiles/_shared/skills/observe-offer-v1/sections/04-판정과-다음-조치.md` |
| 기록 시점 (2026-09-26 추가) | `profiles/_shared/skills/observe-offer-v1/sections/04a-기록-시점.md` |

### 작업별로 읽을 파일

| 작업 | 읽을 파일(이것만) |
|---|---|
| 상품 정보 관측 기록(Noah — `record_type=offer`) | `profiles/_shared/skills/observe-offer-v1/sections/01-원칙.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/02-기록-위치.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/03-필드.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/04-판정과-다음-조치.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/04a-기록-시점.md` |
| 시장비교를 직접 기록할 때(Ava rid 작업 — `record_type=market`) | `profiles/_shared/skills/observe-offer-v1/sections/01-원칙.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/02-기록-위치.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/03-필드.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/03.1-시장비교.md`<br>`profiles/_shared/skills/observe-offer-v1/sections/04a-기록-시점.md` |
| 코드 재확인 판정(`market-code:`) | 읽지 않는다(코드가 처리) |
