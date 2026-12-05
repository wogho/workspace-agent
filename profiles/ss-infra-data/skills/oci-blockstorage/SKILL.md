---
name: oci-blockstorage
description: |
  OCI Block Volume + Boot Volume 관리 skill. 생성/attach/detach/스냅샷/확장.
  "Block Volume", "BV 생성", "디스크 추가", "디스크 연결", "스냅샷",
  "용량 확장", "boot volume", "스토리지" 트리거에 활성화.
  생성/attach는 사용자 확인 단계 필수. 삭제는 거부.
category: devops
---

# oci-blockstorage — Block Storage 관리

## 트리거
- "Block Volume", "BV 생성", "디스크 추가", "디스크 연결", "디스크 attach"
- "스냅샷", "볼륨 백업", "디스크 백업"
- "용량 확장", "디스크 늘리기", "boot volume resize"
- "스토리지", "storage"

## 🔒 정책 (사용자 합의)
| 작업 | 동작 |
|---|---|
| **조회 (list/get)** | 즉시 실행 |
| **BV 생성** | 사용자 확인 단계 — size/AD/성능/VPU |
| **BV attach / detach** | 사용자 확인 단계 |
| **BV 확장** | 사용자 확인 단계 |
| **스냅샷 생성** | 사용자 확인 단계 |
| **BV 삭제** | **무조건 거부** (콘솔에서 직접) |

## 명령 패턴

### 1) BV 목록
```bash
oci bv volume list --compartment-id $COMPARTMENT_OCID --availability-domain $AD --all \
  --query 'data[*].{name:"display-name",size:"size-in-gbs",vpu:"vpus-per-gb",state:"lifecycle-state",attached:"is-attached",in-use-by:"instance-id"}' \
  --output table
```

### 2) BV 생성 (Always Free 적격 옵션만)

**생성 전 사용자 확인 필수 항목:**
- Display name
- Size (50/100GB — Free Tier 적격은 100GB 단위)
- VPU/GB 성능 (Balanced=10 / Lower Cost=0 / Higher=20 — Free Tier는 Balanced만 적격)
- Availability Domain (인스턴스와 동일)
- Compartment

```bash
oci bv volume create \
  --compartment-id $COMPARTMENT_OCID \
  --availability-domain $AD \
  --display-name "<name>" \
  --size-in-gbs 100 \
  --vpus-per-gb 10 \
  --wait-for-state AVAILABLE
```

### 3) BV attach (인스턴스에 연결)
```bash
oci compute volume-attachment attach \
  --instance-id $INSTANCE_OCID \
  --volume-id $BV_OCID \
  --type paravirtualized \
  --wait-for-state ATTACHED
```

### 4) BV detach
```bash
oci compute volume-attachment detach \
  --volume-attachment-id $ATTACH_OCID \
  --wait-for-state DETACHED
```

### 5) BV 확장 (인스턴스 STOP 불필요, 라이브 확장 가능)
```bash
oci bv volume update --volume-id $BV_OCID --size-in-gbs 200 --force
# OS 내부에서 growpart + resize2fs 필요
```

### 6) 스냅샷 생성
```bash
oci bv snapshot create \
  --volume-id $BV_OCID \
  --display-name "<name>" \
  --wait-for-state ACTIVE
```

## ⚠️ Free Tier 한도 (사용자 정책)
- 총 200GB 무료 (계정 전체)
- VPU/GB는 Balanced(10) 또는 Lower Cost(0)만 무료 — Higher Performance는 GB당 과금
- 부트 볼륨은 별도 한도 (인스턴스당 200GB)

## 🚨 안전 가드 (Hard Rules)
- ❌ BV 삭제 (`oci bv volume delete`) → **무조건 거부**, 콘솔에서 직접
- ❌ VPU/GB 20(Higher Performance) 생성 시 경고 표시 (유료 발생 가능)
- ❌ 200GB 초과 생성 시 경고

## OS 내부 마운트 (attach 후, 별도 단계)
```bash
# 1) 디스크 확인
lsblk
sudo fdisk -l

# 2) paravirtualized attach 시 iSCSI 자동 연결 확인
sudo iscsiadm -m session -P 1

# 3) 파티션 + 포맷 (첫 사용 시만)
sudo fdisk /dev/sdb
sudo mkfs.ext4 /dev/sdb1

# 4) 마운트
sudo mkdir -p /mnt/data
sudo mount /dev/sdb1 /mnt/data

# 5) fstab 등록 (UUID 사용)
echo "UUID=$(sudo blkid -s UUID -o value /dev/sdb1) /mnt/data ext4 defaults,_netdev,nofail 0 2" | sudo tee -a /etc/fstab
```

## 부트 볼륨 (Boot Volume) 확장 절차

부트 볼륨 명령은 `oci bv boot-volume` 네임스페이스 (compute가 아님!). 이게 가장 자주 틀리는 부분:

```bash
# 부트 볼륨 목록 (인스턴스의 BV 조회)
oci bv boot-volume list --compartment-id $COMPARTMENT_OCID \
  --availability-domain "$AD" --all --output table

# 부트 볼륨 크기 변경 (STOPPED 상태에서만 가능)
oci bv boot-volume update --boot-volume-id $BOOT_VOLUME_OCID \
  --size-in-gbs 147 --force

# 부트 볼륨 삭제 (절대 금지 — Hard Rule)
# oci bv boot-volume delete  # 호출 차단
```

**부트 볼륨 vs Block Volume 명령 네임스페이스 요약:**

| 자원 | 명령 네임스페이스 | 비고 |
|---|---|---|
| Block Volume | `oci bv volume ...` | BV 생성/조회/스냅샷 |
| Boot Volume | `oci bv boot-volume ...` | 부트 디스크 (인스턴스 get에서 ID 추출) |
| Volume Attachment | `oci compute volume-attachment ...` | attach/detach |

> ⚠️ **`oci compute boot-volume`는 존재하지 않음** — `oci bv boot-volume`이 정답. 이 네임스페이스 혼동으로 한 세션에서 시간을 두 번 잃음.

부트 볼륨 확장 전체 흐름은 `references/boot-volume-expand.md` 참조.

## Pitfalls
- **`oci compute boot-volume`는 존재하지 않음** — `oci bv boot-volume`이 정답 (Boot Volume 명령)
- **BV attach/detach는 `oci compute volume-attachment`** 서비스 — `oci bv volume attach`는 존재하지 않음 (가장 흔한 혼동)
- **BV resize는 라이브 가능** (인스턴스 STOP 불필요) — 부트 볼륨과 정반대
- **Boot Volume resize는 STOPPED 상태에서만 가능** — 인스턴스 STOP 후 실행, AVAILABLE 대기 후 START
- BV 생성 시 `availability-domain` 형식: `<서버>` (인스턴스 get의 AD를 그대로 사용)
- BV 생성 후 `AVAILABLE` 상태까지 30~60초 대기 필요 ( `--wait-for-state AVAILABLE` 권장)
- paravirtualized attach는 OS 안에서 iSCSI initiator 필요 (Ubuntu는 기본 설치됨)
- iscsi attach는 `oci bv volume update` 후 재시작/reattach 필요할 수 있음
- 파티션 생성 시 `fdisk`보다 `parted` 권장 (GPT 2TB 초과 대비)
- `nofail` 옵션: 부팅 시 BV가 없어도 OS 부팅 계속 (필수)
- 부트 볼륨과 Block Volume은 **완전히 다른 자원** — 둘 다 Free Tier 한도 내 무료이지만 별도 카운트
