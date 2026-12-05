---
name: oci-overview
description: |
  OCI 인프라 환경 요약 skill. 테넌트/리전/컴파트먼트/쿼터/Always Free 한도 사용량을
  한 화면에 요약. "OCI 요약", "테넌트 정보", "Free Tier 남은 용량", "컴파트먼트 목록",
  "쿼터 확인" 트리거에 활성화. read-only, 즉시 실행.
category: devops
---

# oci-overview — OCI 환경 요약

## 트리거
- "OCI 요약", "테넌트 정보", "환경 요약", "Free Tier 한도"
- "컴파트먼트 목록", "리전 목록", "내 서비스 한도"
- "내 OCI 상태", "쿼터 확인"

## 사전 조건
- `<OCI 설정 폴더>/config` 가 유효해야 함 (Fingerprint / tenancy OCID / region 모두 매칭)
- `oci` CLI가 PATH에 있어야 함

## 즉시 실행 (read-only, 사용자 확인 불필요)

### 1. 테넌트 + 사용자 정보
```bash
oci iam tenancy get --tenancy-id $TENANCY_OCID --query 'data.{name:name,home-region:home-region}'
oci iam user get --user-id $USER_OCID --query 'data.{name:name,email:email,mfa:is-mfa-activated}'
```

### 2. 컴파트먼트 트리 (재귀)
```bash
oci iam compartment list --compartment-id-in-subtree true --all \
  --query 'data[*].{name:name,id:id,lifecycle:\"lifecycle-state\",desc:description}' \
  --output table
```

### 3. 현재 리전
```bash
oci iam region-subscription list \
  --tenancy-id $TENANCY_OCID \
  --query 'data[*].{region:\"region-name\",status:\"is-home-region\"}' \
  --output table
```

### 4. Compute 인스턴스 요약
```bash
oci compute instance list --compartment-id $TENANCY_OCID --all \
  --query 'data[*].{name:\"display-name\",shape:shape,state:\"lifecycle-state\",AD:\"availability-domain\",private-ip:\"private-ip\"}' \
  --output table
```

### 5. Always Free 한도 추적 (block-storage + compute)
```bash
# 부트 볼륨 합계
oci bv boot-volume list --compartment-id $TENANCY_OCID --all \
  --query 'sum(data[*].\"size-in-gbs\")'

# Block Volume 합계
oci bv volume list --compartment-id $TENANCY_OCID --all \
  --query 'sum(data[*].\"size-in-gbs\")'
```

Always Free 한도 (2026 기준):
- Compute: ARM A1 Flex 4 OCPU / 24GB RAM (계정당 1 인스턴스)
- 부트 볼륨: 인스턴스당 최대 200GB
- Block Volume: 총 200GB (계정 전체)

## 출력 형식
표(table) 형식으로 한 화면에 정리. Free Tier 한도와 현재 사용량을 비교해
"✅ Free Tier 내" / "⚠️ 한도 초과 임박" / "🚨 한도 초과" 표시.

## 안전 정책
- read-only 작업만 수행 — 어떤 변경도 하지 않음
- 결과만 보고하고, 다음 행동 제안은 **ocl-*-skill의 트리거를 안내**만 함
- DB/OKE 관련 호출은 하지 않음 (사용자 정책: 무료 tier 한정)

## Pitfalls (자주 막히는 부분)

### `--query` LexerError: 하이픈 키 문제

OCI CLI의 `--query`는 JMESPath인데 **하이픈 포함 키**(`display-name`, `lifecycle-state`, `size-in-gbs` 등)는 따옴표로 감싸야 함. 그래도 `{name:"display-name"}` 같은 **객체 리터럴에서는 LexerError** 발생.

```bash
# ❌ LexerError (하이픈 키가 객체 리터럴 안)
oci compute instance get --instance-id $ID --query 'data.{name:"display-name"}'

# ✅ 단일 필드 추출은 가능
oci compute instance get --instance-id $ID --query 'data."lifecycle-state"' --raw-output

# ✅ 가장 안전한 패턴: 전체 JSON 받아 python/jq로 가공
oci compute instance get --instance-id $ID --output json | python3 -c "
import sys, json
d = json.load(sys.stdin).get('data', {})
print('name:', d.get('display-name'))
print('state:', d.get('lifecycle-state'))
print('AD:', d.get('availability-domain'))
"
```

복합 출력이 필요하면 `--output json` + python 스크립트가 가장 안정적.

### Fingerprint 형식 (config 작성 시)

`<OCI 설정 폴더>/config`의 fingerprint는 **콜론으로 구분된 16진수** 형식이어야 함 (예: `aa:bb:cc:dd:...`). `xxd -p`로 추출한 평문 hex는 그대로 쓰면 **401 Unauthorized** 발생.

```bash
# ❌ 잘못된 형식
fingerprint=37443bcde691747baf0ba4133cecdbf2

# ✅ 올바른 형식 (콜론 구분)
fingerprint=<서버>

# 변환
FPR=$(openssl rsa -pubin -in $KEY -outform DER 2>/dev/null \
  | openssl md5 -binary | xxd -p -c 256 \
  | sed 's/\(..\)/\1:/g; s/:$//')
echo "$FPR"
```
