---
name: naver-sales-settlement
description: 스마트스토어 판매관리·정산관리 전체 조회(커머스 API 우선, 판매자센터 화면 보조) — 주문 상태, 구매확정·정산 시점, 정산 명세, 동기화
category: smartstore
---

# naver-sales-settlement — 판매관리·정산관리

기준: `project.md` 8.1(정산 시점)·8.2(기록 기준)·8.4(처리 흐름)·9.4(권한). 공통 규칙은 `accounting-web-v1`을 먼저 따른다. 2026-09-28 사용자 요청: 회계팀은 **판매관리·정산관리 메뉴 전체**를 본다.

> **모르는 부분은 공식 안내를 먼저 확인한다.** [커머스 API 문서](https://apicenter.commerce.naver.com/docs/introduction)(주문·정산 API) · [판매자센터 도움말 — 정산](https://help.sell.smartstore.naver.com/index.help)(로그인된 브라우저로 연다).

## 1. 권한 범위

| 할 수 있음 | 하지 않음(담당이 따로 있음) |
|---|---|
| 판매관리 모든 메뉴 **조회**(주문 통합검색·발주/발송·배송현황·구매확정·취소·반품·교환 내역) | 발주확인·발송처리(배송 담당), 취소·반품·교환 승인/거부(사용자 CS) |
| 정산관리 모든 메뉴 **조회·내려받기**(정산내역·건별·일별·부가세신고 내역·세금계산서 조회·충전금/비즈월렛 내역·지급보류) | 정산 계좌 변경, 빠른정산 신청, 지급보류 해제 요청(사용자 결정) |
| 회계 장부 동기화·대조 기록(`ss-acct`) | 고객에게 연락, 환불 실행 |

`ss-naver-api --as ss-accounting-naver`는 **조회 전용**이다(발송·취소 등 변경 호출은 도구가 막는다). 변경이 필요해 보이면 이유와 함께 사용자에게 보고한다.

## 2. API로 읽기 (1순위) — `ss-naver-api --as ss-accounting-naver GET <경로>`

| 알고 싶은 것 | 경로 | 한도·주의 |
|---|---|---|
| 기간별 상품주문(상세 포함) | `/v1/pay-order/seller/product-orders?from=<ISO>&to=<ISO>&rangeType=PAYED_DATETIME` | from~to **24시간 이내**. 날짜는 `2026-09-01T00:00:00.000+09:00`를 URL 인코딩 |
| 상태가 바뀐 주문 | `/v1/pay-order/seller/product-orders/last-changed-statuses?lastChangedFrom=<ISO>` | 24시간 창 |
| 주문번호로 상세 | `POST /v1/pay-order/seller/product-orders/query --data '{"productOrderIds":["…"]}'` | 조회용 POST(허용) |
| 일별 정산 | `/v1/pay-settle/settle/daily?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD` | **1개월 이내** |
| 건별 정산 | `/v1/pay-settle/settle/case?searchDate=YYYY-MM-DD&periodType=SETTLE_CASEBYCASE_SETTLE_BASIS_DATE` | 하루. periodType: `…_SETTLE_BASIS_DATE`(정산 기준일)·`…_SETTLE_SCHEDULE_DATE`(예정일)·`…_SETTLE_COMPLETE_DATE`(완료일)·`…_PAY_DATE`(결제일) |
| 부가세신고 내역(일별·건별) | `/v1/pay-settle/vat/daily`, `/v1/pay-settle/vat/case` (startDate·endDate) | 1개월 이내, **전월까지만** |

- 응답의 주문자 이름·전화·주소·`fulfillrName`은 **읽지도 옮기지도 않는다.** 회계 장부에도 저장하지 않는다.
- 너무 빨리 부르면 `429 GW.RATE_LIMIT` — 0.5초 이상 간격, 걸리면 몇 초 쉬고 다시.
- 한 번에 많은 날짜는 직접 부르지 말고 `ss-acct --as ss-accounting-naver sync --from … --to …`(같은 API, DB에 저장)를 쓴다.

## 3. 판매자센터 화면 (2순위) — API가 없는 메뉴만

- 판매자센터 로그인 Chrome <포트>, 플랫폼과 공유)을 agy 브라우저로 본다. 로그인 절차는 플랫폼 스킬과 같다(`profiles/ss-platform/skills/smartstore-seller-center/SKILL.md` 2-1절 — 비밀번호는 `ss-secret`만, 퀴즈·인증은 사용자).
- 화면으로 보는 것: 정산관리 > **세금계산서 조회**(월별 발행 내역·내려받기), 정산내역 엑셀 내려받기(대조 근거로 보관할 때), 지급보류·충전금 내역.
- **읽기·내려받기만.** 주문 처리 버튼(발송·취소 승인 등)과 설정 저장 버튼은 누르지 않는다. 플랫폼 담당(Mia)이 같은 Chrome을 쓰고 있으면 끝날 때까지 기다린다.
- 내려받은 파일은 자기 작업 폴더로 옮긴 뒤 `ss-acct doc … --kind SETTLEMENT`로 문서함에 보관한다.

## 4. 주문 상태와 회계 의미

| API 상태 | 뜻 | 회계 |
|---|---|---|
| `PAYED` | 결제 완료(발송 전) | 원가 전. 취소되면 원가 없어야 함 |
| `DELIVERING`·`DELIVERED` | 직접전달 발송처리됨 | 원가 1건 있어야 함. **구매확정 대기** |
| `FULFILL_DECIDED` | 구매확정 | 정산 대기 → 다음 영업일 일반정산 |
| `CANCELED`(발송 전) | 취소 | 정산 없음 |
| `RETURNED`, 발송 뒤 취소·반품 클레임 | 환불 | 원가은 이미 있음 → `CUSTOMER_REFUND`, 외부 사이트 환불은 별도(`ORIGIN_REFUND`, Z32) |
| `CANCELED_BY_NOPAYMENT` | 미결제 취소 | 없음 |

정산 시점(8.1): 고객이 직접 구매확정 → 확정일 다음 영업일. 확정 안 하면 **발송처리일 28일째 자동 구매확정 → 다음 영업일 일반정산**(직접전달). 빠른정산 없음. 예정일은 API 값이 있으면 그것을 쓴다.

## 5. 정기 업무

1. **매일(사건 기반, 주문이 있을 때):** `ss-acct --as ss-accounting-naver sync` → 새 구매확정·정산완료·취소 확인. 정산 예정일이 지났는데 완료가 없으면 "정산 지연"으로 보고.
2. **매월 초:** 전월 `ss-acct month YYYY-MM`으로 수치 확인 → `cost-sales-reconcile` 스킬로 대조, `tax-invoice-monthly`로 세금계산서.
3. **이상 신호:** 면세(TAX_FREE)로 기록된 주문·부가세 면세 매출, 수수료율이 평소(결제 약 1.9%·연동 3%)와 크게 다름, 정산액 0·음수 → 근거와 함께 보고.
