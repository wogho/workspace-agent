---
name: smartstore-product-listing
description: 상품명·판매가 결정과 상품 등록·수정, 엑셀 일괄등록 CSV 작성
category: smartstore
---

# smartstore-product-listing — 상품명·가격 결정과 등록

기준: `project.md` 2.1(상품명), 2.3(가격), 2.7(이행수량), 4.1-4번(등록), Z2·Z6·Z7·Z35·Z71, `migrasion.md` M4.

> **모르는 부분은 공식 가이드를 먼저 확인한다.** API: [네이버 커머스API 공식 문서](https://apicenter.commerce.naver.com/docs/introduction) · 웹: [스마트스토어센터 공식 도움말](https://help.sell.smartstore.naver.com/index.help) (로그인 필요 — 판매자센터에 로그인된 agy 브라우저로 연다). 가이드와 이 스킬이 다르면 멈추고 사용자에게 알린다.

판매자센터 접속은 `smartstore-seller-center` 스킬을 먼저 따른다. 재고 규칙은 `smartstore-stock-safety`.

## 목차 — 절별 파일(2026-11-13 분리 · 원문 그대로 옮김)

이 SKILL.md에는 위 머리말(공통 원칙)과 목차만 있다. **본문은 아래 절 파일에 있다 — 작업에 필요한 절 파일만 읽는다(전부 읽지 않는다).**
절 번호(예: '4절')는 그대로다. 경로는 전체 경로로 적었다.

| 절 | 파일 |
|---|---|
| 1. 등록 대상인지 먼저 확인 | `profiles/ss-platform/skills/smartstore-product-listing/sections/01-등록-대상인지-먼저-확인.md` |
| 2. 상품명 (project.md 2.1) | `profiles/ss-platform/skills/smartstore-product-listing/sections/02-상품명.md` |
| 3. 판매가 | `profiles/ss-platform/skills/smartstore-product-listing/sections/03-판매가.md` |
| 4. 등록 방법 — API 우선, 웹 엑셀 일괄등록은 대안 | `profiles/ss-platform/skills/smartstore-product-listing/sections/04-등록-방법.md` |
| 5. 수정 | `profiles/ss-platform/skills/smartstore-product-listing/sections/05-수정.md` |
| 6. 멈추고 보고할 때 | `profiles/ss-platform/skills/smartstore-product-listing/sections/06-멈추고-보고할-때.md` |
| 7. 판매자 상품코드 (내부 SKU, 사용자 결정 2026-09-25) | `profiles/ss-platform/skills/smartstore-product-listing/sections/07-판매자-상품코드.md` |

### 작업별로 읽을 파일

| 작업 | 읽을 파일(이것만) |
|---|---|
| 신규 등록 | `profiles/ss-platform/skills/smartstore-product-listing/sections/01-등록-대상인지-먼저-확인.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/02-상품명.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/03-판매가.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/04-등록-방법.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/06-멈추고-보고할-때.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/07-판매자-상품코드.md` |
| 상품명 수정(정기 반영 6단계) | `profiles/ss-platform/skills/smartstore-product-listing/sections/02-상품명.md`<br>`profiles/ss-platform/skills/smartstore-product-listing/sections/05-수정.md` |
