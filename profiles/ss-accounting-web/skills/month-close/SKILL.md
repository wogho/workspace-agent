---
name: month-close
description: 월 마감 점검표 — 판매·정산 동기화, 세금계산서, 카드 사용, 이행 건수 대조, 정산 입금 확인을 모아 월 상태를 마감으로 올림
category: smartstore
---

# month-close — 월 마감

기준: `project.md` 5.2(월 마감 뒤 기간 잠금·변경 이력), 8.4~8.6. 공통 규칙은 `accounting-web-v1`. 회계 웹 담당(Nora)이 모으고, 네이버 쪽 항목은 Henry(`ss-accounting-naver`)가 맡는다.

> **모르는 부분은 공식 안내를 먼저 확인한다.** 정산 지연·보류는 판매자센터 정산관리 안내.


> **마감 전에 먼저(2026-10-09)**: `ledger-core`(주문별 4개 금액, `ss-acct margin <달>`)와 `refund-adjustment`(취소·반품과 외부 사이트 환불, `ss-acct margin --claims <달>`)를 끝내고 그 결과를 마감 메모에 넣는다.

## 점검표 (매월 10일 전후, 전월)

| # | 항목 | 확인 방법 | 담당 |
|---|---|---|---|
| 1 | 판매·정산 자료 최신 | `ss-acct month YYYY-MM` 값이 웹과 같고, 마지막 동기화가 오늘 | Henry(`sync`) |
| 2 | 네이버 세금계산서 반영 | 웹 세금계산서 탭에 그 달 1장, 정산 수수료와 대조 | Henry(`tax-invoice-monthly`) |
| 3 | 카드 명세서 반영 | 그 달 카드 사용 줄이 있고 미대조 0(또는 사유) | Nora(`card-expense-import`) |
| 4 | 이행 건수 대조 | 월 대조 상태 `OK`(또는 MISMATCH 사유 메모) | Henry(`cost-sales-reconcile`) |
| 5 | 정산 입금 확인 | 계좌 거래내역을 `ss-acct bank`로 넣고 월별 대조의 "계좌 확인"이 `✓ 전부`인지(`deposit.missing` = 0). 자료가 그 달을 덮지 않으면 사용자에게 요청(8.4) | Nora(`deposit-match`) |
| 5-1 | **~월분 회수율(계좌 입금 완료)** | `ss-acct month YYYY-MM`의 `recovery` — 그 달 **결제(판매)분** 정산(완료+예정) 중 계좌 입금 확인 비율(`rate`). **다음 달에 들어온 입금도 판매월로 센다**(`later_months`). 반대로 그 달 계좌에 들어온 **전월 이전 판매분**(`prior_in_month`)은 그 달 매출·회수가 아니다 — 보고에서 섞지 않는다(2026-10-23 사용자 지시: 차기 달 입금 착각 금지). `unmatched`(계좌 자료 기간 안인데 입금 미연결)가 0이 아니면 `deposit-match` | Nora |
| 6 | 문서 정리 | 문서함에 "받음" 상태가 남지 않음 | Nora(`accounting-documents`) |

## 마감

1. 1~6이 모두 끝났거나 남은 항목에 사유가 있으면 `#ss-회계팀`에 요약:
   `2026-09 마감 점검: 판매 12 · 정산 N원 · 9월분 회수율 100%(그중 10월 입금 X원) · 수수료 M원 · 세금계산서 일치 · 카드 23줄(미대조 0) · 원가 대조 일치` — '9월 계좌 입금' 합계(8월 판매분 포함)를 9월 회수·매출로 쓰지 않는다.
2. **사용자가 확인하면** `ss-acct --as ss-accounting-web month YYYY-MM --status CLOSED --memo "마감: <요약>"`. 사용자 확인 없이 마감하지 않는다.
3. 마감 뒤 바뀐 사실(늦은 환불·수수료 환급 등)은 원래 기록을 고치지 않고 다음 달 메모와 새 기록으로 남긴다(조정, 5.2).
