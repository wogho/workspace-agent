---
name: internal-package-manager
description: |
  Ubuntu/Debian apt 패키지 관리 skill. "apt install", "패키지 설치", "패키지 업데이트",
  "apt upgrade", "패키지 검색", "보안 업데이트", "PPA 추가", "snap" 트리거에 활성화.
  install/upgrade/remove는 사용자 확인 단계 필수 (대상 패키지 명시).
category: devops
---

# internal-package-manager — apt 패키지 관리

## 트리거
- "apt install", "패키지 설치", "패키지 업데이트", "apt upgrade"
- "패키지 검색", "apt search", "apt list"
- "보안 업데이트", "보안 패치", "unattended-upgrades"
- "PPA 추가", "add-apt-repository", "snap 설치"

## 🔒 정책 (사용자 합의)
| 작업 | 동작 |
|---|---|
| **조회 (apt list/search/show)** | 즉시 실행 |
| **apt update** | 즉시 실행 (메타데이터 갱신, 변경 없음) |
| **apt install/upgrade/remove** | 사용자 확인 단계 (대상 패키지 명시) |
| **PPA 추가 (add-apt-repository)** | 사용자 확인 단계 |
| **apt dist-upgrade** | **사용자 확인 + 커널 변경 가능성 경고** |
| **do-release-upgrade (Ubuntu major upgrade)** | **무조건 거부** (사용자 정책상 콘솔 작업) |

## 명령 패턴

### 1) 패키지 검색 (즉시 실행)
```bash
# 패키지 검색
apt search <query>

# 패키지 정보
apt show <package>

# 설치된 패키지 목록
apt list --installed

# 업그레이드 가능 패키지
apt list --upgradable

# 특정 패키지 설치 여부
dpkg -l | grep <package>  # ii = 설치됨, un = 미설치
```

### 2) 패키지 설치 (사용자 확인 단계)
```bash
# 메타데이터 먼저 갱신
sudo apt-get update

# 설치 (사용자 확인 — 패키지명, 의존성 표시 후)
sudo apt-get install -y <package1> <package2> ...

# 설치 + 추천 패키지 (--install-recommends가 기본)
sudo apt-get install --no-install-recommends -y <package>  # 추천 패키지 제외

# 특정 버전 설치
sudo apt-get install -y <package>=<version>
```

### 3) 패키지 업데이트 (사용자 확인 단계)
```bash
# 보안 업데이트만 (가장 안전)
sudo apt-get upgrade -y --security

# 일반 업데이트
sudo apt-get upgrade -y

# 의존성 변경 포함 업데이트 (⚠️ 더 공격적)
sudo apt-get dist-upgrade -y
```

### 4) 패키지 제거 (사용자 확인 단계)
```bash
# 설정 파일 유지 제거
sudo apt-get remove -y <package>

# 설정 파일까지 완전 제거
sudo apt-get purge -y <package>

# 불필요 의존성 자동 정리
sudo apt-get autoremove --purge -y

# 자동 제거 방지 표시
sudo apt-mark manual <package>
```

### 5) PPA / 추가 저장소 (사용자 확인 단계)
```bash
# universe/multiverse 등 추가 (Ubuntu 기본)
sudo add-apt-repository -y universe
sudo add-apt-repository -y multiverse
sudo add-apt-repository -y restricted

# 외부 PPA (사용자 확인 — 신뢰성 확인 후)
sudo add-apt-repository -y ppa:<user>/<ppa-name>
sudo apt-get update

# 저장소 제거
sudo add-apt-repository -y --remove ppa:<user>/<ppa-name>
```

### 6) 보안 업데이트 자동화 (사용자 의견)
```bash
# unattended-upgrades 설치
sudo apt-get install -y unattended-upgrades

# 자동 활성화
sudo dpkg-reconfigure -plow unattended-upgrades

# 설정 파일
sudo nano /etc/apt/apt.conf.d/50unattended-upgrades
```

### 7) 패키지 검색 / 파일 위치 (즉시 실행)
```bash
# 어떤 패키지가 파일을 제공하는지
dpkg -S /path/to/file
apt-file search <filename>  # apt-file 미설치 시: sudo apt install -y apt-file && sudo apt-file update

# 패키지 파일 목록
dpkg -L <package>
```

### 8) snap / flatpak (사용자 확인)
```bash
# snap 검색
snap search <query>

# snap 설치
sudo snap install <package>

# snap 목록
snap list
```

## ⚠️ 안전 가드
- ❌ `do-release-upgrade` (Ubuntu major upgrade) → 거부 (OS 자체 변경 위험)
- ❌ 커널 패키지 자동 제거 (linux-image-*, linux-headers-*) → 확인
- ❌ systemd/docker/ssh 등 핵심 서비스 패키지 제거 → 거부
- ❌ 임의 PPA 추가 시 신뢰성 검증 후 사용자 확인

## 사용자 환경 특수 — ARM64 패키지 호환성
Ubuntu ARM (A1.Flex 인스턴스)에서는 일부 패키지가 ARM64 빌드를 제공하지 않을 수 있음:
```bash
# 패키지 아키텍처 확인
dpkg --print-architecture  # aarch64

# 패키지 호환성 확인 (다운로드 가능한 버전)
apt-cache policy <package>
```

## Pitfalls

**Pitfall #1 — apt-get vs apt**
- `apt-get` — 저수준, 스크립트 친화적 (출력 안정적)
- `apt` — 고수준, 진행 막대 표시, 색상 출력
- 자동화에는 `apt-get` 권장, 사용성에는 `apt` 권장

**Pitfall #2 — held 패키지 (업데이트 보류)**
```bash
# 보류 표시
sudo apt-mark hold <package>

# 보류 해제
sudo apt-mark unhold <package>

# 보류된 패키지 목록
dpkg --get-selections | grep hold
```

**Pitfall #3 — unattended-upgrades의 무한 알림**
자동 보안 업데이트 활성화 시 `/var/log/unattended-upgrades/`에 로그 쌓임. cron과 함께 정리 필요.

**Pitfall #4 — apt 캐시 잠금**
다른 프로세스가 apt 실행 중이면 `/var/lib/dpkg/lock-frontend` 잠김. 실행 중인 프로세스 확인:
```bash
sudo lsof /var/lib/dpkg/lock-frontend
sudo fuser /var/lib/dpkg/lock-frontend
```

**Pitfall #5 — PPA 추가 후 apt-get update 실패**
PPA가 깨졌거나 서명 키 문제 시. 해결:
```bash
sudo apt-key list  # 서명 키 확인
sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-keys <KEY>
# 또는 PPA 제거 후 update
```
