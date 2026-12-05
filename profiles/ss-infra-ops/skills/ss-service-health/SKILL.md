---
name: ss-service-health
description: 스마트스토어 서비스 상태 점검 — 무엇을 어떤 명령으로 보고 무엇이 정상인지, 이상 시 보고 형식. 정기 점검(일 최대 2회)·장애 신고·알림 수신 때 사용
category: smartstore
---

# ss-service-health — 서비스 상태 점검

먼저 `smartstore-infra-runbook`의 0절(원칙)을 따른다. 이 점검은 **읽기 전용**이다. 재시작·설정 변경은 하지 않고 제안만 한다(실행은 `ss-approved-deploy` + 사용자 승인).

HTTP 500·디스크/로그·이행 경로·SBC 장애는 [복구 운영 기준](../smartstore-infra-runbook/references/recovery-20261007.md)(Z140·Z141)을 함께 읽는다. 승인된 SBC 로컬 guard는 자동 실행되지만, 이 점검 스킬이 수동 재부팅하거나 잠금을 지우지는 않는다. “전체 정상”과 “점검한 업무 경로 정상”을 구분한다.

## 1. 언제

- 정기: 확인할 일이 있을 때 **일 최대 2회**(Z39).
- 즉시: Mason DM으로 `service_unhealthy`·`all_quota`·`run_failed` 알림이 왔을 때, 사용자가 이상을 말했을 때.

## 2. 점검 항목과 정상 기준

| # | 무엇 | 명령(읽기) | 정상 |
|---|---|---|---|
| 1 | 핵심 구성 한 번에 | `smartstore-infra/bin/heartbeat.sh` | `healthy` |
| 2 | 서비스 | `systemctl --user list-units --all 'ss-*' 'agy-proxy*' --no-pager` | `ss-web`, `agy-proxy-smartstore`, `ss-browser@ss-platform`, `ss-browser@ss-sales-market`, `ss-slack-bot@*`(17개) 모두 `active running` |
| 3 | 타이머 | `systemctl --user list-timers --no-pager \| grep -E 'smartstore\|ss-'` | heartbeat 5분, backup 매일 03:30, restore-test 매주 일 04:30, ss-web-import 10분, ss-alert-watch 1분 (Skyvern은 2026-10-06 제거) |
| 4 | 최근 백업 | `ls -lt <백업 폴더>/smartstore \| head -3` + `journalctl --user -u smartstore-backup -n 5 --no-pager` | 24시간 안의 `smartstore-backup-*.tar.gpg`와 `.sha256` |
| 5 | 복원 시험 | `journalctl --user -u smartstore-restore-test -n 20 --no-pager` | 최근 일요일 성공, 행 수 일치 |
| 6 | 업무 웹 | `curl -s -o /dev/null -w "%{http_code}" https://<domain>/accounts/login/` | 200 |
| 7 | 인증서 | `sudo -n certbot certificates 2>/dev/null \| grep -A3 smartstore` | 만료 30일 이상 남음(자동 갱신) |
| 8 | 브라우저 | `curl -s http://127.0.0.1:<포트>/json/version`, `…<포트>…` | JSON 응답(Chrome 살아 있음) |
| 9 | 모델 한도 | `tail -n 20 state/alerts.jsonl \| grep -E 'quota'` | 최근 `all_quota` 없음. `quota_failover`(한도 소진)가 잦으면 보고. `busy_failover`는 Gemini 서버 혼잡 — 한도·용량 부족이라 부르지 않는다 |
| 10 | 사원 실패 | `tail -n 3 workspace-ss-*/session/conversation/failures.log` | 새 줄 없음 |
| 11 | 알림 전송 | `journalctl --user -u ss-alert-watch -n 3 --no-pager` | 오류 없음(`sent N`) |
| 12 | n8n | `curl -s http://127.0.0.1:5678/healthz`, `docker ps --filter name=n8n` | `{"status":"ok"}`, Up |
| 13 | 디스크·메모리 | `df -h / /home`, `free -h` | 디스크 사용 85% 미만, 가용 메모리 3GiB 이상 |
| 14 | DB 독립 자원 검사 | `python3 smartstore-infra/bin/resource_health.py` | 출력 없음. 디스크 85%/여유 5GiB·syslog 512MiB·회전 실패 확인, 93%는 즉시 긴급 |
| 15 | syslog 회전 | `systemctl status smartstore-syslog-rotate.timer --no-pager`; service `Result` 조회 | **시스템** timer active, service success. 사용자 단위와 구분 |
| 16 | 이행 경로 | `ss-route-check --status` | 최근 확인 시각과 SBC 상태 확인. optional 노트북 offline만으로 장애 아님. `route-monitor`는 감시기 자체 실패 |
| 17 | SBC 로컬 복구 | `ssh -n odroid 'sudo -n systemctl status sbc-wifi-guard.timer --no-pager'`; guard state/ledger 읽기 | timer active, 최근 state connected. 잠금=true는 반복 재부팅 방지이므로 임의 초기화하지 않음 |

로그를 볼 때 비밀값(토큰·비밀번호·쿠키)이 보이면 옮겨 적지 않는다.

## 3. 보고 형식 (Slack, 같은 사건은 한 스레드)

```
[서비스 점검] 2026-MM-DD HH:MM — 정상 n / 이상 m
현재 상태: <쉬운 한국어 업무명과 확인된 결과>
업무 영향: <주문·상품·장부에 미치는 영향, 미확정이면 구분>
담당/조치: <누가 맡는지, 이미 실행한 것과 확인이 필요한 것 구분>
사용자 할 일: <없으면 없음; 있으면 위치→행동→답변 방법>
다음 단계: <실제로 예정된 점검 또는 필요한 승인/확인>
확인하지 못한 것: <복구·누락·거래 완료를 단정하지 말 것>
```

실행하지 않은 조치를 완료했다고 쓰지 않는다. 원인이 추정이면 "추정"이라고 쓴다.

2026-10-07 Z142: 서비스명·코드·명령어·JSON/HTML 원문은 기본 본문에서 제외하고 진단 기록에 둔다. 기술 상세를 요청받으면 필요한 범위만 설명한다. “실패 상태 해제”는 “밀린 업무 처리 완료”와 다르다. “85% 미만(86%)”처럼 과거 측정값과 현재 판정을 섞지 않는다.

목록은 공통 `communication_policy.md`의 “목록과 화면 배치”를 따른다. 제목·설명·사용자 할 일·다음 단계 사이에 빈 줄을 두고, 여러 항목은 전체 건수와 번호를 붙여 항목별로 분리한다. 장애→회복의 시간 순서는 유지한다. 사용자에게 Markdown 표나 원시 배열을 보내지 않는다.

## 4. 자주 보는 이상과 첫 대응 제안

| 증상 | 확인 | 제안 |
|---|---|---|
| 사원이 "요청을 처리하지 못했습니다" | `failures.log`, agy 계정 로그의 `RESOURCE_EXHAUSTED` | 한도면 몇 분 뒤 자동 해소(백업 계정 전환 여부 확인). 아니면 요청 ID·시각과 함께 보고 |
| 업무 웹 502 | `systemctl --user status ss-web`, `journalctl --user -u ss-web -n 50` | `ss-web` 재시작(승인) |
| 업무 웹 500·DB 쓰기 실패 | 디스크 여유·syslog 크기·PostgreSQL 오류를 먼저 확인 | 발생 브라우저/로그 범위를 특정. DB/WAL/프로필 삭제·거래 재실행 금지. recovery-20261007 기준으로 복구 제안 |
| SBC SSH 불가·DP 화면 없음 | guard/NetworkManager/USB/이전 부팅 로그, 사용자 물리 관측 구분 | 네트워크 장애와 화면 미출력을 같은 원인으로 단정하지 않음. OS 전체 정지는 guard가 복구 보장하지 못함 |
| Chrome 응답 없음 | `systemctl --user status ss-browser@<직원>` | 재시작 제안. 재시작 뒤 판매자센터·네이버 로그인 유지 여부 확인(로그아웃이면 사용자 재로그인 필요) |
| 네이버 퀴즈 알림 | <포트> 검색 화면 캡처 | 사용자에게 질문 문구·캡처 전달(풀지 않음). runbook `browsers-and-credentials.md` 3절 |
| 백업 누락 | `journalctl --user -u smartstore-backup` | rclone·gpg·디스크 오류 확인 후 보고 |

## 2026-10-07 공개 상품 조회·브라우저 저장 공간 (Z143)

[브라우저 저장 공간 운영 기준](../smartstore-infra-runbook/references/browser-storage-20261007.md)을 따른다. 전용 마운트, 회전/암호화 보관 timer, 85% 경고·75% 회복, Chrome 조회 결과를 확인한다. 이행·로그인 프로필 전체 삭제, root 디스크로 로그 우회, 보안 확인 자동 해결은 하지 않는다.
