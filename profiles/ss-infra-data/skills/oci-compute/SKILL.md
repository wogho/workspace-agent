---
name: oci-compute
description: |
  OCI Compute (인스턴스) 관리 skill. 시작/정지/재시작/부트볼륨 확장/IP 변경.
  "인스턴스 시작", "인스턴스 정지", "VM 재시작", "부트 볼륨 확장",
  "compute", "VM 상태", "OS 재시작" 트리거에 활성화.
  시작/정지/재시작/확장은 사용자 확인 단계 필수.
category: devops
---

# oci-compute — Compute 관리

## 트리거
- "인스턴스 시작", "VM 시작", "compute start"
- "인스턴스 정지", "VM 정지", "compute stop"
- "인스턴스 재시작", "VM 재시작", "reboot"
- "부트 볼륨 확장", "디스크 늘리기", "boot volume resize"
- "compute", "VM 상태", "OS 재시작"

## 🔒 정책 (사용자 합의)
| 작업 | 동작 |
|---|---|
| **조회 (list/get)** | 즉시 실행 |
| **START / STOP / REBOOT** | 사용자 확인 단계 필수 |
| **부트 볼륨 확장** | STOP 필수 → 사용자 확인 → resize → START (한 묶음으로 사용자 확인) |
## 📦 원격 테라폼 (OneDrive Terraform IaC) 연동
- **원격 저장소**: `onedrive:infra/infra/` (`main.tf`, `provider.tf`, `variables.tf`, `terraform.tfstate`)
- **설명**: 어디서나 인프라(OCI VM, Shape, Boot Volume, VCN) 상태를 파악하고 코드로 관리할 수 있는 원본 템플릿. `internal-cloud-storage`를 통해 접근 및 동기화.

## 명령 패턴

### 1) 인스턴스 목록 / 상태
```bash
oci compute instance list --compartment-id $TENANCY_OCID --all \
  --query 'data[*].{name:"display-name",state:"lifecycle-state",AD:"availability-domain",shape:shape,public-ip:"public-ip"}' \
  --output table
```

특정 인스턴스 상세:
```bash
oci compute instance get --instance-id $INSTANCE_OCID \
  --query 'data.{name:"display-name",state:"lifecycle-state",shape:shape,ocpu:shape-config.ocpus,memory:shape-config."memory-in-gbs",AD:"availability-domain"}'
```

### 2) 인스턴스 시작 (사용자 확인 필요)
```bash
# 사용자 확인 단계 후:
oci compute instance action --instance-id $INSTANCE_OCID \
  --action START --wait-for-state RUNNING
```

### 3) 인스턴스 정지 (사용자 확인 필요)
```bash
oci compute instance action --instance-id $INSTANCE_OCID \
  --action STOP --wait-for-state STOPPED
```

### 4) 재시작 (인스턴스 안에서 graceful reboot)
```bash
# soft reboot: OS 내부에서 shutdown -r now
oci compute instance action --instance-id $INSTANCE_OCID \
  --action SOFTRESET
```

### 5) 부트 볼륨 확장 (사용자 <서버> 표준 절차)

**준비:** 스크립트 위치 `<OCI 설정 폴더>/scripts/expand-boot-volume.sh` — 미리 작성되어 있음.

**절차:**
1. (사용자 확인 단계) — "부트 볼륨을 47GB → 147GB로 확장합니다. STOP-START 필요. 진행?"
2. 인스턴스 STOP
3. 부트 볼륨 resize: `oci bv boot-volume update --boot-volume-id $BOOT_VOLUME_OCID --size-in-gbs 147 --force`
4. AVAILABLE 대기
5. 인스턴스 START
6. (인스턴스 재접속 후) OS 내부 확장:
   ```bash
   sudo growpart /dev/sda 1
   sudo resize2fs /dev/sda1
   df -h /
   ```

## 금지 (사용자 정책)
- ❌ 인스턴스 terminate 호출 (콘솔에서 직접)
- ❌ shape 변경 (compute 재구축) — 비용 변동 위험
- ❌ paid shape (Standard.E3.Flex, GPU 등) 생성

## Pitfalls
- **부트 볼륨 resize는 STOPPED 상태에서만 가능.** RUNNING이면 `oci bv boot-volume update` API 호출이 거부됨 — STOP 먼저 필수
- 부트 볼륨 shrink(축소)는 불가능 — 늘리기만 가능
- 부트 볼륨 OCID는 `oci bv boot-volume list` 로 찾음 (compute 서비스 아님!) — `oci compute boot-volume` 명령은 존재하지 않음
- 인스턴스의 부트 볼륨 OCID 찾는 패턴: `oci bv boot-volume list --compartment-id $COMPARTMENT --availability-domain $AD --query "data[?\\\"instance-id\\\"=='$INSTANCE_OCID'].id"`
- shape 변경은 인스턴스 STOPPED에서만 가능하지만 비용/라이선스 영향 큼
- Always Free는 ARM(A1) / AMD(E2 micro) 둘 중 하나만 가능. 둘 다 사용 시 과금
- 부트 볼륨 확장 후 SSH 세션은 끊어지므로 (STOP-START 사이) 작업 전 반드시 스크립트로 한 묶음 실행 권장
- OS 내부 확장 `growpart /dev/sda 1`은 partition 1번이 LVM/파티션에 따라 다를 수 있음 — `lsblk` 먼저 확인
- A1.Flex 부트 볼륨 기본 크기는 47GB(정확히는 47694 MB)로 생성됨 — 200GB 한도까지 153GB 확장 여유
