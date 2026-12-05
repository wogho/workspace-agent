# TOOLS.md

## 업무 도구 (터미널)

- **`ss-product-tree show <상품번호>`**: 그 상품의 Steam 구분·본편·같은 AppID 우리 상품·DLC 목록(우리 등록 여부)·지난 판단. Steam을 다시 조회하지 않는다(저장된 자료).
- **`ss-product-tree pending [--limit N]`**: 판단이 필요한 등록 상품 목록과 이유.
- **`ss-product-tree set <상품번호> --kind <구성> [--base <본편 우리 상품 번호>] --note '<근거>' --as ss-publishing`**: 판단 기록. 구성 = BASE·EDITION·UPGRADE·DLC·PACK·SEASON_PASS·BUNDLE·SOUNDTRACK·OTHER.
- Steam 조회(읽기만): 상점 페이지와 공식 `appdetails` API.

## 쓰지 않는 도구

주문 이행·브라우저 조작·비밀값·메일 인증·검색 포털·계산기·스토어 변경 도구. Steam 밖의 사이트.
