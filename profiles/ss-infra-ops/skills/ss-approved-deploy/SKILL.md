---
name: ss-approved-deploy
description: 사용자가 승인한 인프라·설정·스킬 변경을 안전하게 반영하는 절차(백업→검증→적용→확인→기록→되돌리기). 서비스 재시작·설정·코드·스킬 배포 전에 반드시 따름
category: smartstore
---

# ss-approved-deploy — 승인된 변경 배포

먼저 `smartstore-infra-runbook` 0절(사용자 결정·금지 사항)을 확인한다. 이 스킬은 **사용자 승인이 있는 변경만** 다룬다.

## 1. 시작 조건

- 누가 무엇을 승인했는지 기록이 있다(Slack 메시지·스레드). CTO 변경안이면 diff와 사용자 승인이 둘 다 있다.
- 변경 대상·이유·영향 범위·되돌리는 방법을 한 줄씩 적을 수 있다.
- 건드리지 않기로 한 것(agy-11·55, 옛 프록시 11434, Hermes config, 기존 infra-ops/blog-ops, `/` 권한)이 대상에 없다.
- 비밀값을 바꾸는 작업이면 값은 사용자가 직접 넣거나 도구가 파일에서 읽게 한다(대화·Slack에 값 없음).

## 2. 절차

1. **백업**: `<운영 저장소>` 안 파일은 **git이 사본**이다 — 시작 전에 `git -C <운영 저장소> status`로 커밋 안 된 변경이 없는지 보고, 있으면 `bin/ss-git-sync -m "배포 전 상태" --push`. 저장소 밖 파일(`<설정 폴더>`, `<사원 홈>/` 원본 등)은 `cp -p <파일> <파일>.bak-YYYYMMDD`(OneDrive 문서는 `old/`에 사본).
2. **변경**: 가장 작은 변경만. OneDrive 파일은 파이썬으로 읽고 쓴다(`sed -i` 입출력 오류).
3. **검증**(적용 전):
   - 파이썬 `python3 -m py_compile <파일>`
   - bash `bash -n <파일>`
   - Django `manage.py check`(+ 모델 변경이면 `makemigrations`/`migrate`)
   - 프런트 `npm run build`(타입 검사 포함)
   - **회귀 시험 `ss-selftest`**(2026-10-11 Z194): 업무 웹·도구 지난 사고 재발 시험 + 운영 폴더 무변경. **실패하면 적용하지 않는다.** 업무 웹은 `ss-web-deploy`(시험 → 빌드 → check → 재시작 → 응답 확인, 시험 실패면 멈춤)로 배포한다. 고친 사고가 있으면 `web/backend/tests/test_regress.py`에 그 경우를 시험으로 추가한다.
   - nginx `sudo nginx -t`
   - systemd `systemctl --user daemon-reload`
4. **적용**: 필요한 단위만 재시작하고 영향 범위를 먼저 알린다.

   | 바꾼 것 | 재시작 |
   |---|---|
   | `employees/*.py`, `agy-accounts.conf` | 없음(다음 요청부터 적용) |
   | `agy_proxy_smartstore.py` | `agy-proxy-smartstore`(진행 중 Hermes 요청 끊김) |
   | 업무 웹 백엔드 | `ss-web-deploy` |
   | 업무 웹 프런트 | `ss-web-deploy --no-restart` |
   | `ss-browser@` 단위·env | 해당 Chrome(로그인 유지 확인 필요) |
   | n8n 워크플로 | `publish:workflow` 후 `docker restart n8n`(n8n 전체 잠깐 중단) |
   | nginx | `sudo systemctl reload nginx` |

   실행 중인 **bash 스크립트는 멈춘 뒤에** 고친다. 프로세스 종료는 `pkill -f` 대신 PID·명령줄(어느 직원인지) 확인 후 `kill`.
5. **확인**: 서비스 `active`, 헬스(`heartbeat.sh`), 기능 한 번 시험. 시험 흔적(시험 요청 기록·임시 파일·임시 세션·가짜 실행 파일)은 지우고 원래 상태로 돌려 놓는다.
6. **기록**:
   - `인프라 구성 보고서.md`에 무엇·왜·되돌리기를 추가한다.
   - 사용자 결정이면 project.md Z표에 추가 제안한다.
   - Slack에는 결과·남은 일을 보고한다.
   - 이 스킬이나 runbook이 틀렸으면 수정안을 CTO에게 넘긴다.
   - **git 커밋**: 저장소 안 변경이면 `smartstore-infra/bin/ss-git-sync -m "Z번호 내용" --push`(비밀값 검사 통과해야 커밋됨, `ss-git-manage`).
7. **되돌리기**: 저장소 안 파일은 `git -C <운영 저장소> checkout <직전 커밋> -- <경로>`(파일 단위, `reset --hard`·force push 금지), 저장소 밖은 `.bak-YYYYMMDD`로 복원하고 같은 재시작을 한다. 복원 뒤에도 확인(5)을 다시 한다.

## 3. 자주 하는 배포의 요점

- **모델 계정 추가·교체**: runbook `models-and-proxy.md` 2절(`agy-add-account.sh` 쓰지 않음, 로그인 코드는 기록하지 않음), 배정 파일만 고치면 적용.
- **새 도메인·HTTPS**: `certbot certonly` + 전용 server 블록. `certbot --nginx` 자동 설치 금지.
- **n8n 워크플로**: runbook `n8n-and-alerts.md` 4절(권한 600 임시 파일, 컨테이너 안 `chown node`, 끝나면 삭제, 인증정보 암호화 확인).
- **스킬 배포**: 사원 스킬 폴더(`profiles/<직원>/skills/…`)에 반영한다. 공유 스킬은 `shared-smartstore/skills`(심볼릭 링크)에 둔다. 운용 중인 결제·이행 스킬은 사원이 스스로 고치지 않는다.
- **SBC 복구/재부팅 정책(Z141)**: [운영 기준](../smartstore-infra-runbook/references/recovery-20261007.md)을 읽는다. 2026-10-07 승인된 로컬 자동화는 조건 내에서 매번 재승인 없이 동작한다. 이 승인을 수동 재부팅·이력 삭제·조건 완화로 확대하지 않는다. 파일 변경 전 SBC timer 중지와 service inactive를 확인하고, 실제 재부팅 없이 경계/잠금 분기를 모의 시험한다. 배포 후 정상 연결·예약 실행·SOCKS를 검증하고 실제 재부팅 시험 여부를 구분해 기록한다. 되돌릴 때 재부팅 이력을 보존한다.
- **DB**: 스키마는 Django 마이그레이션으로만. 복구는 다른 이름으로 먼저 복원해 확인.

## 2026-10-07 공개 상품 조회·브라우저 저장 공간 (Z143)

[브라우저 저장 공간 운영 기준](../smartstore-infra-runbook/references/browser-storage-20261007.md)을 따른다. 전용 마운트, 회전/암호화 보관 timer, 85% 경고·75% 회복, Chrome 조회 결과를 확인한다. 이행·로그인 프로필 전체 삭제, root 디스크로 로그 우회, 보안 확인 자동 해결은 하지 않는다.

- **직원 실행 환경 검증(2026-10-08 교훈)**: SSH에서 도구가 성공해도 agy 직원 환경은 별도 HOME·런타임 디렉터리·세션 버스를 쓴다. systemd 사용자 작업은 실제 Unix 사용자의 관리자에 연결하고, 배포 확인은 해당 직원과 같은 환경에서도 수행한다. 도구 시작 실패를 사이트 보안 확인 실패로 단정하지 않는다.
