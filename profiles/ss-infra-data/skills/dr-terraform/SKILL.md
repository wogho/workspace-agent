---
name: dr-terraform
description: Liam(ss-infra-data) — 3일마다 지금 서버 전체 구성을 Terraform으로 만들어(OCI 서버 생성부터 백업 시점까지 한 번에 복원) 검증하고 OneDrive smartstore/백업에 올림. 서버가 없어졌을 때 복원 안내
category: smartstore-infra
version: dr-2026-10-06
---

# dr-terraform — 서버 재해 복구 Terraform (Liam)

사용자 지시(2026-10-06): 3일에 한 번 지금까지의 모든 구성요소를 Terraform으로 작성하고, 서버가 완전히 없어지면 그 Terraform으로 **OCI 서버 생성부터 백업 시점까지 한 번에** 구축되게 하고, OneDrive `smartstore/백업`에 올린다.

## 1. 구성
| 무엇 | 위치 |
|---|---|
| 생성 명령 | `ss-dr-terraform`(= `smartstore-infra/dr/ss_dr.py`) — 옵션 `--json`, `--no-upload`(시험), `--no-archive`(시험) |
| Terraform 원본(고정 코드) | `smartstore-infra/dr/template/` — versions·variables·main(네트워크·부트 볼륨·서버)·restore(복원)·scripts/restore.sh·README |
| 만든 묶음(로컬 5개) | `<백업 폴더>/dr/<날짜_시각>/` — `terraform/`(+`live.auto.tfvars.json` 실제 OCI 값, `manifest/` 설치 목록), `sysconfig-*.tar.gpg`(시스템 설정, 암호화), `inventory.md`, `report.json` |
| OneDrive | `onedrive:smartstore/백업/terraform/<날짜_시각>/`, `…/latest/`(30일 보관), 루트 `README.md` |
| 업무 데이터 | 매일 03:30 `smartstore-backup-*.tar.gpg`(`onedrive:infra/smartstore-backups`, 30일) — 복원은 그 최신본 |
| 마지막 결과 | `state/dr-last.json` |
| 설정 | `<비공개 설정>`(없으면 기본값) — `boot_backup`(부트 볼륨 백업 만들기, 기본 false), `keep_boot_backups`, `keep_remote_days` |

복원 방식 두 가지(README 1절): `boot_backup`(OCI 부트 볼륨 백업으로 서버 전체 + 일일 백업으로 최신화, 7일 안 백업이 있을 때 자동 선택) / `fresh`(새 Ubuntu에 설치 + 시스템 설정 묶음 + 일일 백업 + 앱 재설치).

## 2. 정기 실행 (3일마다, n8n `infra-dr-3d`)
1. `state/dr-last.json`에서 `stamp`, `ok`, `validate.valid`, `upload.remote` 존재 여부, 경고 개수만 읽는다. 파일 전체·`report.json` 원문·OCI 구성·IP·OCID·비밀값은 출력하지 않는다.
2. 최근 성공 후 3일 미만이면 타이머가 이미 유효한 결과를 만들었으므로 생성은 건너뛰고 결과를 보고한다. 마지막 결과가 실패면 예약 작업에서 `ss-dr-terraform --json`을 1회 실행한다. 결과가 없거나 3일 이상이면 생성 서비스가 실행 중이 아닌지 확인하고 `ss-dr-terraform --json`을 1회 실행한다. 진행 중이면 겹쳐 실행하지 않고 상태를 보고한다.
3. 끝까지 기다린 뒤 `dr-last.json`의 상태 필드만 다시 읽고, 직전 묶음의 `inventory.md`는 식별값을 출력하지 않고 구성 차이만 요약한다.
4. 보고는 결과(생성 시각·검증·업로드 여부·기본 복원 방식·구성 차이·경고)만 마스킹해 기록한다. 재시도는 이 예약 실행에서 1회로 제한하고 연속 재시도하지 않는다.

## 3. 지켜야 할 것
- **비밀을 출력·전송하지 않는다.** 묶음 안 `sysconfig-*.tar.gpg`는 암호화돼 있고, `terraform/` 폴더에는 OCID·CIDR·포트·패키지 목록만 있다(키·토큰·암호 없음). 새 항목을 넣을 때도 비밀이 평문 폴더로 가지 않게 한다.
- **백업 암호**(`<비공개 설정>`)는 서버와 OneDrive `smartstore/백업/키/backup.passphrase`(2026-10-06 사용자 결정, 생성 명령이 3일마다 동기화)에만 둔다. 내용을 출력하거나 Slack·보고서·채팅에 넣지 않는다. OneDrive 사본이 서버 것과 다른지는 해시로만 비교한다(`rclone cat … | sha256sum`).
- **OCI 생성·삭제 작업**(부트 볼륨 백업 만들기·지우기, 인스턴스·네트워크 변경)은 사용자 승인 후에만(infra 스킬 운영 정책). `dr.json`의 `boot_backup`을 사원이 스스로 켜지 않는다.
- Terraform `apply`는 서버가 없어진 상황에 **운영자 PC에서** 한다. 살아 있는 서버에서 apply 하지 않는다(무료 등급 A1 1대 — 새 서버를 만들 수 없고, 만들면 비용·충돌).
- OneDrive에는 rclone 원격(`onedrive:`)으로 올린다. FUSE 마운트(`<클라우드 마운트>`)에 직접 쓰지 않는다.

## 4. 서버가 없어졌을 때 (사용자 안내)
OneDrive `smartstore/백업/terraform/latest/terraform/README.md` 순서대로: PC 준비물(Terraform·OCI 키·SSH 키·백업 암호 파일) → `terraform.tfvars`에 PC 경로 → `terraform init/plan/apply` → 새 IP로 도메인 DNS A 레코드 변경 → 인증서·Slack·OneDrive·판매자센터 로그인 확인. Liam은 사용자 질문에 이 순서로 안내하고, 복원 후 `/var/log/ss-dr-restore.log`의 실패 단계를 함께 본다.

## 5. 구성요소가 바뀌었을 때
새 서비스·컨테이너·/etc 설정이 생겼는데 묶음에 안 들어가면 `ss_dr.py`의 `ETC`·`HOME_PATHS`·`OPT` 목록이나 `restore.sh`에 추가가 필요하다 → 변경 제안을 diff로 써서 인프라 운영(Mason)·사용자 승인 후 반영(직접 고치지 않음).

## 6. 관련 스킬
`infra`(OCI·OS 진입점 — Terraform 원격 `onedrive:infra/`는 옛 Paperclip 구성, 지금 서버는 이 스킬의 묶음이 정본), `oci-compute`·`oci-network`·`oci-blockstorage`·`oci-iam`·`oci-overview`·`oci-safeops`, `internal-cloud-storage`(rclone OneDrive), `internal-rsync`, `internal-disk-optimizer`, `internal-package-manager`, `internal-network-firewall`, `ss-backup-restore-check`.
