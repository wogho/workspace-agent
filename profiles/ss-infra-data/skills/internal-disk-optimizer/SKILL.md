---
name: internal-disk-optimizer
description: |
  인스턴스 디스크 용량 최적화, 3일 주기 자동 점검, Kanban 및 Slack 승인 라이프사이클 skill.
  "디스크 사용량", "디스크 정리", "용량 최적화", "큰 파일", "Docker 정리", "로그 정리",
  "용량 확보", "용량 상태", "수동 점검", "/status", "/check" 트리거에 활성화.
category: devops
---

# internal-disk-optimizer — 디스크 용량 최적화 및 3일 주기 자동화

## 트리거
- "디스크 사용량", "디스크 정리", "용량 최적화", "큰 파일", "용량 확보"
- "용량 상태", "디스크 상태", "티켓 현황", "/status", "/infra"
- "수동 점검", "점검 실행", "/check"
- "Docker 정리", "docker prune", "로그 정리", "journalctl", "/tmp 정리"
- `승인 INFRA-...`, `/approve INFRA-...`, `거부 INFRA-...`, `/reject INFRA-...`

---

## 1. 🖥️ Internal Infra 연결 관련 (호스트 OS 정리 명령어 & 원칙)

### 1) 시스템 점검 명령어 (조회 - 즉시 실행 가능)
* **전체 디스크 용량**: `df -h /`
* **Docker 용량 점검**: `docker system df`
* **저널 로그 사용량**: `journalctl --disk-usage`
* **임시 파일 사용량**: `du -sh /tmp`
* **대용량 파일 검색**: `find / -type f -size +500M -exec ls -lh {} + 2>/dev/null`

### 2) 안전 최적화 실행 명령어 (승인 획득 후 실행)
```bash
# 1. Docker 빌드 캐시 및 댕글링 이미지 정리
docker builder prune -f
docker image prune -f

# 2. 7일 초과 systemd 저널 로그 정리
sudo journalctl --vacuum-time=7d

# 3. 임시 세션 잔여물 정리
rm -rf /tmp/agy-runtime-* /tmp/scoped_dir*
```

### 3) 🔒 보안 및 금지 정책 (사용자 합의)
* **조회 작업 (`df`, `du`, `find`)**: 즉시 실행
* **정리/최적화 작업**: 반드시 칸반 티켓 발행 및 사용자 승인 후 실행
* **절대 금지 명령어**: `rm -rf /`, `rm -rf /*`, `dd`, `mkfs` (무조건 거부)

---

## 2. 🤖 Hermes Agent 연결 관련 (3일 주기 스케줄 & Slack/Kanban)

### 1) 3일 주기 자동 점검 및 24시간 안전 라이프사이클 (`infra_capacity_optimizer.py`)
* **스크립트 경로**: `.hermes/scripts/infra_capacity_optimizer.py`
* **라이프사이클 흐름**:
  1. **정기 점검 (3일 주기 09:00 KST)**: Hermes Cron `8b50cc4c158d`가 점검 및 리포트 작업 실행
  2. **Kanban 티켓 생성**: `tasks` 테이블에 `blocked` (승인 대기, 24h 기한) 티켓 발행 (`INFRA-xxxx`)
  3. **Slack 보고**: `#infra-storge` (`C0XXXXXXXXX`)로 점검 리포트 전송
  4. **승인 분기**:
     * **24시간 이내 승인 시 (`승인 INFRA-xxxx`)**: 최적화 실행 ➔ Kanban 상태 `done` (완료) ➔ Slack 완료 리포트
     * **거부 시 (`거부 INFRA-xxxx`)**: 작업 취소 ➔ Kanban 상태 `archived` (보관) ➔ Slack 안내
     * **24시간 무응답 시 (Timeout)**: 파괴적 작업 미실행 ➔ Kanban 상태 `archived` ➔ Slack 자동 취소 통보
  5. **만료 스케줄 방식**: 티켓 생성 시 `infra-ticket-expiry-<ticket-id>.timer`를
     정확히 24시간 뒤로 한 번만 예약한다. 매시간 Hermes Cron으로 확인하거나 LLM을 호출하지 않는다.
     서버/봇 재시작 시 대기 티켓만 한 번 읽어 one-shot timer를 복구한다.

### 2) Slack 실시간 대화형 인터랙션 (`infra-slack-bot.service`)
* **소통 채널**: `#infra-storge` (`C0XXXXXXXXX`)
* **데몬 서비스**: `systemctl --user status infra-slack-bot.service`
* **지원 명령어**:
  * `승인 INFRA-xxxx` or `/approve INFRA-xxxx`: 1초 내 승인 감지 ➔ 최적화 실행 ➔ 결과 보고
  * `거부 INFRA-xxxx` or `/reject INFRA-xxxx`: 즉시 취소 처리
  * `용량 상태` or `/status`: 실시간 디스크 사용량 및 대기 티켓 브리핑
  * `수동 점검` or `/check`: 즉시 정밀 점검 실행 및 새 티켓 발행
