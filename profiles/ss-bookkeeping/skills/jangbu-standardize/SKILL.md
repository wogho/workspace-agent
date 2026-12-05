---
name: jangbu-standardize
description: 경리 — 사용자가 준 카드 명세서·계좌 내역을 korean-jangbu-for(ss-jangbu)로 표준화·계정과목 분류해 회계팀 결과와 교차 검증하는 참고 장부(정본 아님)
category: smartstore
---

# jangbu-standardize — 경리 참고 장부 (korean-jangbu-for)

기준: `project.md` 5.4(경리 테스트 도구와 삼성카드), Z10·Z21(같은 원본을 회계 웹과 경리 도구가 **각각** 분석, 정본 반영은 회계팀만), 9.4(경리: 사용자 제공 원본 가져오기·분류·승인 CSV, 회계 정본 직접 덮어쓰기 금지). 2026-09-28 구축.

> 도구 출처: [kimlawtech/korean-jangbu-for](https://github.com/kimlawtech/korean-jangbu-for) — 원저작자 **@kimlawtech (SpeciAI)**, Apache-2.0, 고정 버전 d8c2875(v0.2.0). 산출물(장부·BS/PL·리포트)은 **참고용 초안**이며 세무신고·회계감사를 대체하지 않는다. 보고에 이 출처와 면책을 한 줄로 붙인다.
>
> **모르는 부분은 공식 안내를 먼저 확인한다.** 업스트림 문서: `smartstore-infra/jangbu/upstream/README.md`, 하위 스킬 설명 `…/upstream/skills/jangbu-*/SKILL.md`(참고만, 그 안의 설치·CODEF 절차는 실행하지 않는다).

## 1. 역할과 경계

- 같은 원본(카드 명세서·계좌 거래내역)을 회계팀(Nora)과 **따로** 분석해 결과를 맞춰 보는 **교차 검증** 담당이다. 회계 장부(웹·DB)에 쓰지 않는다(`ss-acct` 쓰기 금지, 읽기 `ss-acct month`·`ss-acct list`만).
- 데이터는 경리 전용 SQLite `<경리 데이터 폴더>/finance.db`(회계 PostgreSQL과 공유하지 않음).
- **개인 결제는 넣지 않는다**(사용자 2026-09-28): 카드 명세서에서 **스토어 외부 사이트(외부 사이트·외부 사이트·외부 사이트·외부 사이트·외부 사이트, 결제 수단 경유 포함)** 줄만 옮긴다. 나머지는 이름·금액을 쓰지 않고 줄 수만.
- CODEF 자동 수집(홈택스·은행·카드 로그인)은 쓰지 않는다 — 도구가 막아 두었다. 사용자가 직접 BYOK 키를 만들고 승인하기 전에는 제안만.

## 2. 도구 — `ss-jangbu <도구> '<JSON>'`

| 도구 | 쓰는 때 |
|---|---|
| `mcp_health` | 시작 전 상태 확인(거래 수·룰 수) |
| `ingest_raw` | 표준 CSV 적재. 카드: `{"file_path":"<절대경로.csv>","source_type":"card","account_id":"samsung-727"}` (열: `date,merchant,amount,approval_no` — **approval_no 필수**, 3절 2번) · 계좌: `{"file_path":"…","source_type":"bank","account_id":"hana-6007","bank":"hana"}` (열: `거래일시,적요,입금액,출금액`) |
| `classify_with_rules` | `{"start_date":"YYYY-MM-DD","end_date":"YYYY-MM-DD"}` 룰로 계정과목 분류, 실패 ID 반환 |
| `list_transactions` | `{"start_date":…,"end_date":…,"unclassified_only":true}` 마스킹된 목록 |
| `apply_classification` | 룰이 못 한 건: `{"transaction_id":…,"internal_account":"<계정>","confidence":0.8,"source":"llm"}` — 외부 사이트 결제는 상품(원가) 원가 계정, 네이버 정산 입금은 매출 입금 |
| `export_report` | `{"report_type":"monthly_pl"|"card_analysis"|"cash_flow","period_start":…,"period_end":…}` |
| `export_djournal` | 기간 분개장(세무사 전달 CSV 형식) |

## 3. 절차 (사용자가 새 명세서·계좌 내역을 줬을 때, 또는 요청 시)

1. 원본을 작업 폴더로 복사(OneDrive `회계자료/카드내역/`·`계좌내역/` 또는 회계 웹 문서함의 원본 — 문서함 경로는 `ss-acct list docs`).
2. **스스로 읽어** 표준 CSV를 만든다(Nora의 CSV를 베끼지 않는다 — 독립 검증). 삼성카드 xlsx는 `일시불` 시트의 이용일·가맹점·**원금**(청구할인·해외수수료할인 뺀 실제 청구액)을 쓰고 `합계` 줄은 제외(`card-expense-import` 스킬 2절과 같은 해석, `profiles/ss-accounting-web/skills/card-expense-import/SKILL.md`). 계좌는 머리글 위 제목 줄을 빼고 CSV로.
   - **`approval_no`에 줄마다 고유 참조를 넣는다**: 삼성카드 엑셀에는 승인번호가 없어, 비우면 도구가 `카드:날짜:가맹점:금액`으로 중복을 판별해 **같은 날 같은 금액 결제 2건 중 1건을 버린다**(2026-09-28 시험: 2026-01-10 외부 사이트 20,215원 ×2 중 1건 누락). 값은 `samsung-727:<청구월>:<명세서 순서 3자리>`(예 `samsung-727:2026-02:004`) — 같은 명세서를 다시 넣어도 같은 값이라 중복은 그대로 막힌다.
3. `ss-jangbu ingest_raw …` → `classify_with_rules` → 남은 건 `apply_classification`(근거가 약하면 사용자 확인). 외부 사이트 결제는 룰로 **`상품원가(게임 키)`**(국세청 상품매출원가 451), 네이버 정산 입금은 **`상품매출`**로 자동 분류된다(설정 `smartstore-infra/jangbu/ogw_rules.sql`, 인프라가 적용).
4. **교차 검증**: 청구월(또는 기간)별 줄 수·합계를 회계팀 값과 비교 — `ss-acct list cards YYYY-MM`(이용월)·`ss-acct month YYYY-MM`. 같으면 "일치", 다르면 줄 단위로 차이(날짜·가맹점·금액)를 찾아 원인 후보를 적는다. 어느 쪽이 맞는지 확정하지 않고 Nora·사용자에게 넘긴다.
5. 필요하면 `export_report`(`monthly_pl`은 `"year"` 인자 필요)·`export_djournal` 결과(`<경리 데이터 폴더>/reports/`)의 경로만 보고(Slack에 원문 붙이지 않음). **주의**: 업스트림 손익(pl)은 카드 취소·환불(입금 방향)을 '수익'으로 잡는다 — 교차 검증은 손익표가 아니라 줄 수와 **순합계**(결제 − 취소)로 한다.
6. `#ss-경리팀` 보고: `2026-02 카드(삼성 727): 경리 13줄 230,366원 = 회계 13줄 230,366원 → 일치` + 출처·면책 한 줄.
7. 불일치를 풀지 못하면 "CFO 확인 요청"으로 표시한다 — 경리팀·회계팀의 최고 책임자는 CFO Sophia다(2026-10-19 Z283, `accounting-web-v1` 5절).

## 4. 금지

- 회계 장부(웹·DB) 쓰기, 신고·제출, 금융기관 로그인, 자격증명 입력·저장.
- 카드번호·계좌번호 전체·주민번호를 CSV·보고에 쓰기(끝 4자리까지만).
- 같은 원본을 두 번 적재(적재 전 `list_transactions`로 그 기간이 이미 있는지 확인).
