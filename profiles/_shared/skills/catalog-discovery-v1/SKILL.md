---
name: 외부 사이트-discovery-v1
description: 새 상품 발굴 파밍(판매 가능 10개가 될 때까지 라운드 반복, 라운드당 1차 통과 최대 10개) — 외부 사이트 목록에서 장부에 없는 한국 활성화 가능 게임을 찾아 1차(Steam 정가 대비 40% 이상 저렴) 통과분을 신규 후보로 기록한다
metadata:
  category: smartstore
---

# 외부 사이트-discovery-v1 — 외부 사이트 새 상품 발굴 (Noah)

기준: project.md 4.1(발굴 → 1차 → 2차 → 장부 → 등록), 2.1·2.2, Z102(외부 사이트만), Z103, **Z145·Z150(발굴→등록 연쇄, 등록 10개까지)**.
화면 읽기·판정은 `origin-<외부 사이트>`, Steam 정가는 `steam-list-price`(`ss-steam-price`), 기록 형식은 `observe-offer-v1`을 그대로 따른다.

## 목차 — 절별 파일(2026-11-13 분리 · 원문 그대로 옮김)

이 SKILL.md에는 위 머리말(공통 원칙)과 목차만 있다. **본문은 아래 절 파일에 있다 — 작업에 필요한 절 파일만 읽는다(전부 읽지 않는다).**
절 번호(예: '4절')는 그대로다. 경로는 전체 경로로 적었다.

| 절 | 파일 |
|---|---|
| 1. 언제·얼마나 (2026-10-09 사용자 결정 Z150: 발굴부터 최종 등록까지 하나의 목표, 시간·횟수 대신 연쇄) | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/01-언제-얼마나.md` |
| 2. 어디서 찾나 (이 순서) | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/02-어디서-찾나.md` |
| 3. 후보 하나 확인 | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/03-후보-하나-확인.md` |
| 4. 보고 (스레드 답, 이 형식만) | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/04-보고.md` |
| 6. 코드 1차 거르기 결과 처리 (2026-10-11 Z195 — 정식버전의견 4-3, 매시간 관측 Z163과 같은 방식) | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/06-코드-1차-거르기-결과-처리.md` |
| 5. 하지 않는 것 | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/05-하지-않는-것.md` |

### 작업별로 읽을 파일

| 작업 | 읽을 파일(이것만) |
|---|---|
| 발굴 라운드(코드 1차 거르기 결과를 받은 작업 — 지금 기본) | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/06-코드-1차-거르기-결과-처리.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/03-후보-하나-확인.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/04-보고.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/05-하지-않는-것.md` |
| 코드 거르기가 꺼져 직접 찾을 때 | `profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/01-언제-얼마나.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/02-어디서-찾나.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/03-후보-하나-확인.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/04-보고.md`<br>`profiles/ss-sales-catalog/skills/외부 사이트-discovery-v1/sections/05-하지-않는-것.md` |
