---
name: ss-backup-restore-check
description: 인프라(Mason, Liam 보조) — 매일 03:30 암호화 백업·매주 일 04:30 복원 시험·3일마다 재해 복구 묶음·healthchecks 결과를 확인하고, 실패·누락·대상 빠짐을 찾아 보고·복구한다
category: smartstore-infra
version: ss-backup-restore-check-2026-10-09
---

# ss-backup-restore-check — 백업·복원 확인

기준: 인프라 보고서 4절, project.md Z132·Z133·Z151, Mason 운영 안내서 `references/db-and-backup.md`.

## 1. 무엇이 언제
| 항목 | 주기 | 결과 위치 |
|---|---|---|
| 일일 암호화 백업 `smartstore-backup` | 매일 03:30 | `<백업 폴더>/smartstore/smartstore-backup-<날짜>.tar.gpg`(+ .sha256) · OneDrive `infra/smartstore-backups` · healthchecks 'smartstore-backup'(1일+2시간) |
| 복원 시험 `smartstore-restore-test` | 매주 일 04:30 | journal(`journalctl --user -u smartstore-restore-test`) |
| 재해 복구 Terraform 묶음(Liam) | 3일마다 04:00 | `state/dr-last.json`, OneDrive `smartstore/백업/terraform/` |
| 보관 | 로컬 7일 · OneDrive 30일 | `backup.sh`의 LOCAL_KEEP_DAYS·REMOTE_KEEP |
- 백업 대상: 업무 DB, n8n(워크플로·자격증명·설정), Hermes 설정·사원 프로필·**스킬 원본**, `smartstore-infra`, 비밀 파일·암호화 자격증명·키, 공유 자료(정책·관측), 회계 문서, 메일함.

## 2. 매일 확인 (정기 점검·heartbeat 알림 때)
1. `systemctl --user show smartstore-backup -p Result,ExecMainExitTimestamp` → success, 오늘 03:30대.
2. `ls -la <백업 폴더>/smartstore | tail -3` → 오늘 파일·sha256, 크기가 전날과 크게 다르지 않음(±30%).
3. 실패면 `journalctl --user -u smartstore-backup -n 30`:
   - `tar … file changed as we read it`(코드 1) → 경고로 처리되게 고쳐져 있음(Z151). 그래도 실패면 다른 원인.
   - 디스크 부족 → `resource_health.py`·디스크 정리 후 `systemctl --user start smartstore-backup`.
   - rclone 실패 → OneDrive 연결 확인(로컬 백업은 남음).
4. 다시 돌려 성공하면 `#ss-인프라팀`에 원인·조치·새 파일 크기를 한 줄로.

## 3. 매주 확인 (일요일 복원 시험 뒤)
- 복원 시험 결과 success인지, 실패면 바로 보고(2026-10-04 이틀 실패가 묻혔던 사례 — 감시 `unit_failed`도 알림).
- 새로 생긴 서비스·폴더가 백업 대상에 들어 있는지 `backup.sh`의 목록과 대조(새 사원 프로필·새 상태 폴더 등). 빠졌으면 추가안을 사용자 승인으로.

## 4. 하지 않는 것
- 백업 파일 삭제·보관 기간 변경·암호 변경(사용자 승인), 복원을 운영 DB에 덮어쓰기(시험은 별도 DB에서만).
