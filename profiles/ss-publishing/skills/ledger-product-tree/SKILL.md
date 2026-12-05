---
name: ledger-product-tree
description: 상품장부 정리 — 등록 상품의 구성(본편·에디션·업그레이드·DLC·팩·시즌 패스·번들)을 Steam 자료로 판단해 ss-product-tree set으로 기록(트리 계산·링크는 코드)
category: smartstore
---

# ledger-product-tree — 상품장부 정리 (Grace)

기준: 2026-11-22 사용자 결정 — 우리가 등록한 상품만 트리를 만든다 · 상품장부 상세에 본편·DLC를 보여 주고 등록된 DLC는 '상품장부 보기', 미등록 DLC는 글자로만 · Grace는 Steam까지만 조회.

## 누가 무엇을

- **코드(이미 함)**: Steam 공식 자료로 본편↔DLC 관계를 저장하고, 상품장부 상세에 링크·글자를 그린다. 새 DLC가 등록되면 저절로 링크가 된다.
- **나(Grace)**: Steam 자료만으로 정할 수 없는 **우리 상품의 구성**만 판단해 기록한다.

## 절차(상품마다)

1. `ss-product-tree show <번호>` — Steam 구분, 본편, 같은 AppID 우리 상품, DLC 목록을 본다.
2. 상품명과 비교해 구성을 정한다(아래 기준). 애매하면 Steam 상점 페이지 `https://store.steampowered.com/app/<AppID>`의 이행 옵션(에디션 구성)만 본다.
3. 확신하면 기록: `ss-product-tree set <번호> --kind <구성> [--base <본편 우리 상품 번호>] --note '<근거 한 줄>' --as ss-publishing`
4. 확신이 없으면 기록하지 않고 보고에 '보류 — 이유'.

## 구성 기준

| 구성 | 언제 | --base |
|---|---|---|
| BASE 본편 | 기본판(스탠다드). 같은 AppID에 에디션이 있어도 가장 기본인 것 | 없음 |
| EDITION 에디션 | 본편을 **포함**한 상위판(디럭스·얼티밋·GOTY·완전판·통합팩·합본) | 같은 게임의 BASE 우리 상품(있으면) |
| UPGRADE 업그레이드 | 본편이 **있어야** 쓰는 상위판 전환권(이름에 업그레이드·Upgrade) | BASE 우리 상품(있으면) |
| DLC | 추가 콘텐츠 하나(확장판·캐릭터·시나리오) | BASE 우리 상품(있으면) |
| PACK 팩 | 아이템·스킨·의상 묶음(이름에 Pack·팩, 본편 필요) | BASE 우리 상품(있으면) |
| SEASON_PASS | 시즌 패스·이어 나올 DLC 묶음 | BASE 우리 상품(있으면) |
| BUNDLE 번들 | 서로 다른 게임 여럿을 묶은 것 | 없음 |
| SOUNDTRACK | 사운드트랙 | BASE 우리 상품(있으면) |
| OTHER | 위에 안 맞음(근거에 이유) | — |

## 주의(실제 사례)

- 상품명이 DLC·팩인데 장부 AppID가 **본편 AppID**인 경우(예: 아웃라스트 트라이얼 'Unholy Night Pack' 상품에 본편 1304930, 실제 DLC는 3307910): 구성은 PACK/DLC로 기록하고 근거에 "장부 AppID가 본편 — 실제 DLC AppID <번호>, 확인 필요"라고 적는다. AppID는 고치지 않는다.
- 같은 AppID를 여러 우리 상품이 쓰면 보통 하나가 BASE, 나머지는 EDITION/UPGRADE다. 이름(디럭스·얼티밋·업그레이드)으로 가르고, 이름만으로 모르면 Steam 이행 옵션을 본다.
- 가격·판매 여부·마진은 판단하지 않는다.

## 보고

`all-team-support` 3절 형식: 한 줄 요약 + `상품 · 구성 · 본편 · 근거` 표.
