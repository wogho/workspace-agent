---
name: internal-cloud-storage
description: |
  OneDrive, Google Drive, OCI Object Storage, S3 등 rclone 기반 클라우드 스토리지 연동 skill.
  OneDrive OAuth 인증, rclone remote 설정, rclone mount, rclone sync/copy/bisync, 자동 마운트 systemd 서비스.
  "onedrive", "OneDrive", "rclone", "클라우드 스토리지", "구글 드라이브", "rclone mount", "cloud sync" 트리거에 활성화.
category: devops
---

# internal-cloud-storage — OneDrive & rclone 클라우드 스토리지 연동

## 트리거
- "onedrive", "OneDrive", "원드라이브", "MS 365 드라이브"
- "rclone", "rclone mount", "rclone sync", "클라우드 스토리지"
- "구글 드라이브", "GDrive", "S3 스토리지", "rclone 설정"

## 동작
rclone 도구를 활용한 OneDrive 및 클라우드 스토리지 연동/동기화/마운트 관리의 단일 진입점.
상태 및 목록 조회, dry-run은 즉시 실행 / OAuth 인증 토큰 입력, 마운트 서비스 등록, 원격 파일 대량 삭제는 사용자 확인 후 진행.

## 🔒 정책 (사용자 합의)
| 작업 | 동작 |
|---|---|
| **rclone 버전 및 remote 목록 조회 (`rclone listremotes`, `rclone ls`)** | 즉시 실행 |
| **Dry-run 클라우드 동기화 시뮬레이션 (`rclone sync --dry-run`)** | 즉시 실행 |
| **OneDrive OAuth remote 신규 추가 (`rclone config`)** | 사용자 확인 단계 (인증 URL 및 Token 등록) |
| **rclone mount 및 systemd 자동 마운트 등록** | 사용자 확인 단계 (마운트 디렉터리 명시) |
| **원격 파일 대량 삭제 (`rclone purge`, `rclone delete`)** | **삭제 대상 명시 후 사용자 직접 확인** |

## ✅ 현재 연동 상태 (2026-08-04 확정)
- **연동 remote**: `onedrive:` (Microsoft OneDrive Personal)
- **설정 파일**: `<비공개 설정>` (`chmod 600` 보안 설정 완료)
- **전체 용량**: 1.005 TiB (사용 중: ~47.4 GiB, 여유 용량: ~981.6 GiB)

## 연동 가이드 (OneDrive 연동 절차)

### 1) OneDrive Remote 설정 (rclone)
```bash
# 1. rclone config 시작
rclone config

# 2. n (New remote) -> 이름: onedrive -> Storage: onedrive (Microsoft OneDrive)
# 3. Client ID / Secret: 기본값 (Enter)
# 4. Config remote for auto config? -> n (헤드리스 SSH 서버 환경이므로 n 선택)
# 5. 로컬 PC 브라우저에서 `rclone authorize "onedrive"` 실행 후 생성된 JSON 토큰 코드를 터미널에 붙여넣기
```

### 2) OneDrive 파일 조회 및 동기화 (명령 패턴)
```bash
# OneDrive remote 디렉터리 목록 조회 (즉시 실행)
rclone lsd onedrive:

# OneDrive 원격 파일 동기화 시뮬레이션 (즉시 실행)
rclone sync backups/ onedrive:Backups/ --dry-run -P

# 실제 동기화 실행 (사용자 확인 후)
rclone sync backups/ onedrive:Backups/ -P --stats 5s
```

### 3) OneDrive 로컬 마운트 (`rclone mount`)
```bash
# 마운트 포인트 생성
mkdir -p <클라우드 마운트>

# 백그라운드 마운트 실행 (VFS 캐시 적용으로 읽기/쓰기 성능 향상)
rclone mount onedrive: <클라우드 마운트> \
  --vfs-cache-mode full \
  --vfs-read-chunk-size 32M \
  --daemon

# 마운트 해제
fusermount -u <클라우드 마운트>
```

### 4) systemd 자동 마운트 서비스 등록 (부팅 시 자동 로드)
```ini
# /etc/systemd/system/rclone-onedrive.service
[Unit]
Description=Rclone OneDrive Mount Service
After=network-online.target
Wants=network-online.target

[Service]
Type=notify
ExecStart=/usr/bin/rclone mount onedrive: onedrive_mount \
  --config=.config/rclone/rclone.conf \
  --vfs-cache-mode full \
  --allow-other
ExecStop=/bin/fusermount -u onedrive_mount
Restart=on-failure
RestartSec=10
User=ubuntu

[Install]
WantedBy=default.target
```

### 5) OAuth 토큰 관리 및 재인증 (Token Management)
```bash
# OAuth Access Token 만료 일시 조회 (즉시 실행)
python3 -c "
import json, re
with open('.config/rclone/rclone.conf') as f:
    m = re.search(r'\"expiry\":\"([^\"]+)\"', f.read())
    if m: print('OneDrive Access Token Expiry:', m.group(1))
"

# Refresh Token 기반 토큰 강제 갱신 / 재인증 (사용자 확인 후)
rclone config reconnect onedrive:
```

## 위임 경계
- **이 skill이 처리**: rclone, OneDrive, Google Drive, S3 등 클라우드 스토리지 연동/마운트/동기화
- **internal-rsync로 위임**: 동일 서버 내 디렉터리 복사 또는 SSH 기반 서버 간 rsync 전송
- **internal-api-credentials로 위임**: `<비공개 설정>` 비밀값(OAuth token) 권한 보호 (`chmod 600`)

## ⚠️ 안전 가드 (Hard Rules)
- ❌ 헤드리스(SSH) 서버에서 `auto config? y` 선택 금지 (웹브라우저 미설치로 인증 실패)
- ❌ `rclone sync` 시 원본 및 대상 방향 미확인 실행 금지 (방향 거꾸로 설정 시 원격 데이터 덮어쓰기 위험)
- ❌ `rclone.conf` 파일 평문 터미널 출력 금지 (OAuth refresh token 포함)

## Pitfalls

**Pitfall #1 — Remote Authorization (헤드리스 인증)**
OCI 인스턴스는 GUI 브라우저가 없으므로 `rclone config` 시 auto config에서 `n`을 입력하고, 사용자 로컬 PC에서 `rclone authorize "onedrive"`를 실행해 얻은 result token JSON을 복사해서 붙여넣어야 합니다.

**Pitfall #2 — VFS Cache Mode 미적용 시 쓰기 오류**
`rclone mount` 시 `--vfs-cache-mode full` 인자를 지정하지 않으면 무작위 파일 쓰기나 수정 작업 시 `Function not implemented` 또는 I/O 에러가 발생합니다.

**Pitfall #3 — Refresh Token 만료**
OneDrive 토큰은 지속적으로 갱신되지만 장기간 마운트하지 않거나 MS 계정 비번 변경 시 토큰이 만료될 수 있습니다. 이 경우 `rclone config reconnect onedrive:`로 재인증이 필요합니다.
