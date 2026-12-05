# Boot Volume 확장 (STOP-START 필요 절차)

인스턴스의 OS 디스크가 가득 찼을 때 부트 볼륨을 키우는 표준 절차. 2026-07-29 <서버> (A1.Flex ARM, 부트 47GB → 147GB)에서 검증됨.

## 사전 진단

```bash
# 사용 가능한 부트 볼륨을 컴파트먼트 + AD로 조회 (인스턴스 get의 vnics 필드는 비어있을 수 있음)
oci bv boot-volume list \
  --compartment-id $TENANCY_OCID \
  --availability-domain "$AD" \
  --all \
  --output table
```

인스턴스 metadata에서 OCID 확인:
```bash
BOOT_VOLUME_OCID=$(curl -sf -H "Authorization: Bearer Oracle" \
  -L http://<ip>/opc/v2/instance/metadata/boot_volume_id 2>/dev/null)
```

## 확장 절차 (사용자 확인 단계 필수)

사용자에게 명확히 알리고 동의를 받아야 함:
- 인스턴스 STOP → START 필요 (1-3분 downtime)
- 부트 볼륨 삭제/축소 불가, 늘리기만 가능
- OS 내부 `growpart` + `resize2fs` 별도 필요

## 자동화 스크립트

`<OCI 설정 폴더>/scripts/expand-boot-volume.sh` (사용자 인스턴스에 검증된 버전):

```bash
#!/bin/bash
set -euo pipefail
export PATH="<사용자 bin>:$PATH"

BOOT_VOLUME_OCID="<paste OCID here>"
INSTANCE_OCID="<paste OCID here>"
TARGET_SIZE_GB=147
AD="<서버>"

# 1) STOPPED 확인
STATE=$(oci compute instance get --instance-id "$INSTANCE_OCID" \
  --query 'data."lifecycle-state"' --raw-output 2>/dev/null)
if [ "$STATE" != "STOPPED" ]; then
  echo "인스턴스가 STOPPED가 아닙니다. 콘솔에서 STOP 먼저."
  exit 1
fi

# 2) resize
oci bv boot-volume update --boot-volume-id "$BOOT_VOLUME_OCID" \
  --size-in-gbs "$TARGET_SIZE_GB" --force

# 3) AVAILABLE 대기
for i in {1..30}; do
  STATE=$(oci bv boot-volume get --boot-volume-id "$BOOT_VOLUME_OCID" \
    --query 'data."lifecycle-state"' --raw-output 2>/dev/null)
  SIZE=$(oci bv boot-volume get --boot-volume-id "$BOOT_VOLUME_OCID" \
    --query 'data."size-in-gbs"' --raw-output 2>/dev/null)
  echo "[$i] state=$STATE size=${SIZE}GB"
  [ "$STATE" = "AVAILABLE" ] && [ "$SIZE" = "$TARGET_SIZE_GB" ] && break
  sleep 5
done

# 4) START
oci compute instance action --instance-id "$INSTANCE_OCID" \
  --action START --wait-for-state RUNNING
```

스크립트가 STOP-START까지 한 번에 처리. STOP 단계만 사용자가 콘솔에서 직접.

## SSH 끊김 대비

인스턴스 STOP-START 사이클에서 SSH 세션이 끊김. 자동 재시작이 안 되는 프로세스:
- `hermes gateway` → 죽음
- `hermes dashboard` → 죽음

재접속 후 `<OCI 설정 폴더>/scripts/restart-hermes.sh`로 gateway 복구.

## OS 내부 확장 (재접속 후)

```bash
sudo growpart /dev/sda 1
sudo resize2fs /dev/sda1
df -h /
```

OS 내부 표시 크기는 보통 OCI 할당보다 약간 작게 표시됨 (예: OCI 100GB → OS 96GB). 정상.

## Free Tier 한도
- A1.Flex ARM 인스턴스: 부트 볼륨 200GB까지 무료
- Always Free 정책상 늘리기만 가능, 축소 불가
