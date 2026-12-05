---
name: internal-rsync
description: |
  rsync 기반 파일 동기화 skill. 원격 백업, 증분 전송, 작업공간 미러링.
  "rsync", "동기화", "원격 백업", "미러링", "증분 전송" 트리거에 활성화.
category: devops
---

# internal-rsync — 파일 동기화 / 원격 백업

## 트리거
- "rsync", "동기화", "원격 백업", "미러링"
- "증분 전송", "디렉터리 복사", "서버 간 파일 이동"
- "ssh + rsync", "scp 대신 rsync"

## 동작
파일/디렉터리 동기화 작업의 단일 진입점. 로컬 간 / 원격 간 / 작업공간 미러링 세 가지 패턴을 다룬다.
조회(dry-run)는 즉시 실행 / 실제 전송은 사용자 확인 후 진행.

## 🔒 정책 (사용자 합의)
| 작업 | 동작 |
|---|---|
| **Dry-run 시뮬레이션 (`--dry-run -v`)** | 즉시 실행 |
| **로컬 디렉터리 동기화/백업** | 대상 경로 확인 후 진행 |
| **원격 SSH rsync 전송** | 대상 IP/포트/SSH 키 확인 후 진행 |
| **대량 삭제 옵션 (`--delete`) 동반 작업** | **삭제 위험 사전 고지 후 사용자 직접 확인** |

## 명령 패턴

### 1) Dry-run 시뮬레이션 (즉시 실행)
```bash
# 실제로 파일을 복사하지 않고 변경 대상만 시뮬레이션
rsync -avnh --exclude='.git' /path/to/src/ /path/to/dst/
```

### 2) 안전한 로컬 백업 (사용자 확인 후)
```bash
# 타임스탬프, 권한 보존 및 진행률 표시
rsync -avhP --exclude='node_modules' --exclude='.cache' /path/to/src/ /path/to/dst/
```

### 3) 원격 SSH 동기화 (사용자 확인 후)
```bash
# Custom SSH 포트 및 키 사용 원격 전송
rsync -avhP -e "ssh -i <SSH 키> -p 22" /local/dir/ ubuntu@<remote_ip>:/remote/dir/
```

### 4) 이어받기 기능 포함 대용량 전송 (사용자 확인 후)
```bash
# 끊김 시 부분 전송 파일 유지 및 재개
rsync -avhP --partial --append-verify /local/large-file.tar.gz user@remote:/remote/path/
```

## 위임 경계
- **이 skill이 처리**: rsync (로컬/원격), ssh 기반 동기화
- **internal-cloud-storage로 위임**: OneDrive, Google Drive, OCI Object Storage, S3 등 rclone 기반 클라우드 연동/마운트
- **oci-blockstorage로 위임**: Block Volume 스냅샷 / 클론

## ⚠️ 안전 가드 (Hard Rules)
- ❌ dry-run 확인 없이 `--delete` 옵션 사용 금지 (원본 누락 시 대상 파일 즉시 소실)
- ❌ Trailing Slash (`/`) 유무 미확인 전송 금지 (`src` vs `src/` 차이 주의)

## Pitfalls

**Pitfall #1 — Trailing Slash (`/`) 유무에 따른 경로 구조 차이**
- `rsync -a /src /dst` → `/dst/src/...` 생성 (디렉터리 자체 복사)
- `rsync -a /src/ /dst` → `/dst/...` 내부 파일 직접 복사 (디렉터리 내용 복사)

**Pitfall #2 — `--delete` 사용 시 소실 위험**
`--delete` 옵션 사용 시 원본에 없는 파일이 대상 디렉터리에서 삭제됩니다. Source 경로 입력 오타 시 Target 디렉터리 전체가 날아갈 수 있습니다.

**Pitfall #3 — 원격 SSH 호스트 키 및 권한 문제**
SSH 접속 키 비번(passphrase) 입력 또는 Host key verification failure 발생 시 rsync가 비대화형 모드에서 정지될 수 있으므로 `ssh -o StrictHostKeyChecking=accept-new` 옵션을 필요시 고려해야 합니다.
