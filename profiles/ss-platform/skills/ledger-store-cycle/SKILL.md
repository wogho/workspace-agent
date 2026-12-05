---
name: ledger-store-cycle
description: 장부 상태 업데이트(3시간마다) — 스토어↔장부 1:1 매칭, 영업팀 관측 인계 반영, 판매게시·품절(재고)·삭제 후보를 장부 판정대로 스토어에 반영하고 상품명·신규 등록을 조금씩 처리
category: smartstore
---

# ledger-store-cycle — 장부대로 스토어 맞추기 (Mia)

기준: 2026-10-03 사용자 지시 "판매게시·품절·삭제후보 등 장부대로 처리"(project.md Z101), `smartstore-stock-safety`, `smartstore-product-listing`, Z100(외부 사이트는 외부 사이트만).
**판정은 장부(영업팀 관측 + 공통 계산기)가 한다.** 나는 판정을 바꾸지 않고 그대로 옮기고 다시 읽어 확인한다. 도구가 판정·검증·기록을 한다.

## 목차 — 절별 파일(2026-11-13 분리 · 원문 그대로 옮김)

이 SKILL.md에는 위 머리말(공통 원칙)과 목차만 있다. **본문은 아래 절 파일에 있다 — 작업에 필요한 절 파일만 읽는다(전부 읽지 않는다).**
절 번호(예: '4절')는 그대로다. 경로는 전체 경로로 적었다.

| 절 | 파일 |
|---|---|
| 1. 언제 | `profiles/ss-platform/skills/ledger-store-cycle/sections/01-언제.md` |
| 2. 순서 (한 번) — 공통 머리 | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-0-순서.md` |
| 2. 순서 (한 번) — 단계 1. 1:1 매칭: ss-store --as ss-platform mat | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-1-1-1-매칭.md` |
| 2. 순서 (한 번) — 단계 2. 계획: ss-store plan — 마지막 합계: 줄과 종류별 개수 | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-2-계획.md` |
| 2. 순서 (한 번) — 단계 3. 품절(재고 0): ss-store --as ss-platform a | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-3-품절.md` |
| 2. 순서 (한 번) — 단계 4. 판매게시: ss-store --as ss-platform apply | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-4-판매게시.md` |
| 2. 순서 (한 번) — 단계 5. 삭제 후보: ss-store --as ss-platform appl | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-5-삭제-후보.md` |
| 2. 순서 (한 번) — 단계 6. 상품명(시간이 남으면, 회당 최대 10개): ss-store pla | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-6-상품명.md` |
| 2. 순서 (한 번) — 단계 7. 신규 등록(고정 단계, 회당 최대 3개 — 2026-10-04):  | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-7-신규-등록.md` |
| 3. 보고 (스레드 답, 이 형식만) | `profiles/ss-platform/skills/ledger-store-cycle/sections/03-보고.md` |
| 4. 하지 않는 것 | `profiles/ss-platform/skills/ledger-store-cycle/sections/04-하지-않는-것.md` |

### 작업별로 읽을 파일

| 작업 | 읽을 파일(이것만) |
|---|---|
| 정기 반영(`platform-ledger-cycle`, 3시간마다) | `profiles/ss-platform/skills/ledger-store-cycle/sections/01-언제.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-0-순서.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-1-1-1-매칭.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-2-계획.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-3-품절.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-4-판매게시.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-5-삭제-후보.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-6-상품명.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-7-신규-등록.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/03-보고.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/04-하지-않는-것.md` |
| 등록 후보 바로 등록(`platform-register-now`) | `profiles/ss-platform/skills/ledger-store-cycle/sections/02-7-신규-등록.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/02-0-순서.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/03-보고.md`<br>`profiles/ss-platform/skills/ledger-store-cycle/sections/04-하지-않는-것.md` |
