---
name: ss-retention-purge
description: 인프라(Mason) — 보관 기간 규칙(키·고객 메일 원문 30일, 키 메일 사본 30일, 검색 근거 60일, 지휘본부 자료 30일, 백업 로컬 7일·원격 30일, 브라우저 저장 상한, 새는 임시 파일)이 실제로 지켜지는지 매일 정리 타이머 결과로 확인한다
category: smartstore-infra
version: ss-retention-purge-2026-10-09
---

# ss-retention-purge — 보관 기간 정리 확인

기준: project.md Z20(고객 이메일·전달 정보 원문 1개월), Z143(브라우저 저장 상한), Z151, 인프라 보고서. **정리 규칙을 바꾸거나 정리 대상을 늘리는 것은 사용자 승인** — 이 스킬은 '지켜지는지' 확인한다.

## 1. 규칙과 담당 타이머
| 대상 | 보관 | 정리 |
|---|---|---|
| 상품 전달 정보 원문·이미지 키·고객 메일(이행 기록, 암호화) | 30일 | `ss-key-purge` 매일 04:25(`ss-fulfill purge`) — 끝 4자리·가림 값·해시는 남김 |
| 키 메일 사본(noreply 보낸편지함·휴지통) | 30일 | `ss-mail-retention` 매일 04:20 |
| 네이버 검색 근거 | 60일 | `ss-naver-search`가 저장할 때 오래된 것 정리 |
| 지휘본부 점검 자료(hq/날짜) | 30일 | `ss-hq-pack` |
| 일일 백업 | 로컬 7일 · OneDrive 30일 | `backup.sh` |
| 브라우저 로그·캐시 | 고정 상한(로그 2GiB·임시/캐시 4GiB), 완료 로그는 암호화해 OneDrive 30일 | `ss-browser-storage-check`(1분)·`-archive`(5분) |
| 새는 임시 파일 | 2시간 지난 것 | `ss-tmp-cleanup` 매시 |

## 2. 매일 확인
1. `for u in ss-key-purge ss-mail-retention ss-tmp-cleanup ss-browser-storage-check; do systemctl --user show $u -p Result,ExecMainExitTimestamp; done` → 모두 success·최근 시각.
2. `journalctl --user -u ss-key-purge -n 5` → 정리 건수(0도 정상). 오류면 원인 보고.
3. 30일 넘은 원문이 남았는지 표본 확인: `ss-fulfill --as ss-infra-ops list`의 오래된 기록에 원문 표시가 없어야 한다(도구가 원문을 출력하지 않음 — 상태만 본다).
4. 디스크 사용률 85%↑ 알림(`disk_full`)이 오면 위 표의 어느 것이 커졌는지부터 본다(`du -sh`).

## 3. 하지 않는 것
- 키·메일 원문을 직접 열어 보기, 수동 삭제로 기록 이력을 지우기, 보관 기간 임의 변경.
