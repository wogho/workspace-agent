---
name: ss-git-manage
description: 운영 원본 git 관리 — 비공개 저장소(<비공개 저장소>) 동기화·비밀값 검사·이력 조회·되돌리기·알림 대응. git·커밋·이력·"언제 바뀌었나"·되돌리기·git 알림을 다룰 때 읽음
category: smartstore
---

# ss-git-manage — 운영 원본 git 관리 (Mason, 2026-10-11 Z184·Z185)

먼저 `smartstore-infra-runbook` 0절(사용자 결정·비밀값 규칙)을 지킨다. 바꾸는 작업은 `ss-approved-deploy` 절차와 사용자 승인 뒤에만 한다.

## 1. 무엇이 어디에

| 항목 | 값 |
|---|---|
| 저장소 | `<운영 저장소>`(main) → **github.com/<비공개 저장소> (비공개)** |
| 공개 저장소 | github.com/wogho/workspace-agent — **사용자가 따로 지시하기 전에는 절대 올리지 않는다** |
| 자동 동기화 | `ss-git-sync.timer` 매일 03:10·15:10 → `bin/ss-git-sync -m "정기 동기화(자동)" --push` |
| 상태 | `state/git-sync.json`(last_run·last_ok·rc·step·last_commit), 검사 결과 `git-secretscan.txt`(파일:줄·종류만, 값 없음) |
| 인증 | 서버 `gh` 로그인(wogho) — 풀리면 사용자가 다시 로그인 |

**저장소에 들어가는 것:** 업무 웹(`web/`), 도구(`bin/`), 사원 실행기(`employees/`), 운영 유닛 원본(`systemd/`), `<설정 폴더>`에만 있는 유닛 사본(`systemd-user/`, 링크 목록 `links.txt`), 사원 스킬·SOUL/AGENTS·영업 정책(`hermes/`), n8n 워크플로(`n8n/`, 자격증명 제외), 재해 복구 생성기(`dr/`), 메일 구성·안내 이미지.

**절대 안 들어가는 것(`.gitignore`):** 비밀값(ss-secret `.enc`, `.env`, 토큰·키), 고객 데이터(메일함·관측·주문), 상태 DB·로그·세션, `maintenance/`, `*.bak*`, 엑셀·CSV·PDF(옛 장부 엑셀에 상품 전달 정보가 있었음).

## 2. 동기화 도구 동작(`bin/ss-git-sync`)

1. 저장소 밖 원본을 **저장소 전용 폴더**로 모은다: `<사용자 systemd 폴더>`의 실제 파일 → `systemd-user/`(링크는 복사 안 함), `<사원 홈>/` 스킬·지침·정책 → `hermes/`, n8n → `n8n/`.
2. **링크 검사**: 커밋할 링크가 끊겼거나 자기 자신을 가리키면 멈춘다.
3. **비밀값 검사**(`bin/ss-git-secretscan`): 토큰·개인 키·상품 전달 정보·개인 메일 모양 + **ss-secret·env의 실제 비밀값 41개와 대조**. 하나라도 걸리면 커밋하지 않는다.
4. 커밋 → `--push`면 GitHub로. 바뀐 것이 없어도 밀린 커밋이 있으면 올린다.

옵션: `-m "Z번호 내용"` 메시지, `--check` 검사만(커밋 안 함), `--push`.

**⚠ 2026-10-11 사고(Z185):** 첫 버전이 `<사용자 systemd 폴더>` → 저장소 `systemd/`로 복사했다. 그런데 사용자 유닛 다수가 **저장소 `systemd/` 파일을 가리키는 링크**라, 링크가 원본을 덮어 30개 유닛이 자기 자신을 가리켰다. daemon-reload 뒤 타이머 11개가 멈췄다(감시·하트비트·백업 포함, 약 4분). 10-10 03:30 백업에서 되돌렸다.
→ **규칙: 동기화는 런타임이 읽는 폴더(`systemd/`, `bin/`, `employees/`, `web/`)에 절대 쓰지 않는다.** 저장소 전용 폴더에만 쓴다. 새 원본을 추가할 때도 같다.

## 3. Mason이 하는 일

**알림 대응**(#ss-인프라팀, 감시 `ops_watchdog`):

| 알림 | 뜻 | 할 일 |
|---|---|---|
| `git_sync_failed` · 비밀값 검사 | 올리려던 파일에 비밀값 의심 | `git-secretscan.txt`의 파일:줄을 읽는다(값은 보지도 옮기지도 않는다). 진짜 비밀이면 그 파일을 `.gitignore`에 넣거나 값을 ss-secret으로 옮기는 변경안을, 오탐이면 검사 규칙 수정안을 사용자에게 올린다 → 승인 뒤 반영 |
| `git_sync_failed` · 푸시 | GitHub 로그인 풀림·네트워크 | 사용자에게 "Claude Code 입력창에 `! gh auth login`"을 요청한다(로그인은 사용자만). 네트워크면 다음 실행을 기다린다 |
| `git_sync_failed` · 링크 검사 | 끊긴·자기 참조 링크 | **런타임 폴더가 덮였는지 먼저 확인**한다(`unit_file_broken` 동반 여부, `ls -la <사용자 systemd 폴더>`) |
| `git_stale` | 30시간 넘게 성공 없음 | `systemctl --user status ss-git-sync.timer`, `journalctl --user -u ss-git-sync -n 40` |
| `unit_file_broken`(긴급) | 유닛 링크가 끊기거나 자기 자신을 가리킴 | 지금 도는 것은 돌지만 재시작하면 안 뜬다. 원본을 `git -C <운영 저장소> show <커밋>:systemd/<파일>` 또는 매일 백업에서 확인하고, 사용자 승인 뒤 되돌려 `systemctl --user daemon-reload` |

**이력 조회(읽기 — 승인 불필요):**
- `git -C <운영 저장소> log --oneline -20` · `git log -- <경로>` · `git show <커밋> --stat` · `git diff <커밋>..HEAD -- <경로>`
- "이 스킬 줄 언제 들어갔나" → `git log -S '<문구>' -- hermes/`
- Ava가 오탐 신고로 스킬에 넣은 규칙도 다음 동기화 커밋에 남는다.

**되돌리기(바꾸는 일 — 사용자 승인 필요):**
1. 무엇을 어느 커밋으로 되돌릴지와 영향을 사용자에게 한 줄로 알리고 승인을 받는다.
2. 파일 단위로 `git -C <운영 저장소> checkout <커밋> -- <경로>`(전체 `reset --hard`·`push --force` 금지).
3. `ss-approved-deploy` 3~5단계(검증·적용·확인).
4. `bin/ss-git-sync -m "Z번호 되돌림: …" --push`.

**배포 뒤 기록:** 승인된 변경을 반영하면 `bin/ss-git-sync -m "Z번호 내용" --push`로 바로 커밋한다(정기 동기화를 기다리지 않음). 수정 전 `.bak-*` 사본은 이제 git이 대신한다. 다만 OneDrive 문서처럼 저장소 밖 파일은 계속 사본을 남긴다.

## 4. 하지 않는 것

- 공개 저장소에 올리기, 저장소 공개 전환, 다른 원격 추가.
- `--force` 푸시, `reset --hard`, 이력 다시 쓰기(rebase·filter) — 비밀값이 이력에 들어갔다면 사용자에게 알리고 토큰을 먼저 바꾸게 한다(이력 삭제보다 값 교체가 먼저).
- 비밀값 검사 건너뛰기, `.gitignore`에서 비밀·고객 데이터 규칙 빼기.
- 비밀값·검사에 걸린 값 출력.
