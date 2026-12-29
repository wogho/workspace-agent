# Workspace Agent

<p align="center">
  <img src="docs/assets/workspace-agent-hero.svg" alt="Workspace Agent technical architecture" width="100%">
</p>

<p align="center">
  <strong>Role-based AI operations architecture</strong><br>
  <sub>Reasoning, workflow automation, browser execution, and human decisions separated by explicit boundaries.</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/AI%20Employees-20-6C5CE7?style=for-the-badge" alt="20 AI employees" />
  <img src="https://img.shields.io/badge/Source%20of%20Truth-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL source of truth" />
  <img src="https://img.shields.io/badge/Workflow-n8n-EA4B71?style=for-the-badge&logo=n8n&logoColor=white" alt="n8n workflow orchestration" />
  <img src="https://img.shields.io/badge/Automation-Self--hosted-111827?style=for-the-badge&logo=docker&logoColor=white" alt="Self-hosted automation" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-D22128?style=for-the-badge&logo=apache&logoColor=white" alt="Apache License 2.0" /></a>
</p>

<p align="center">
  <a href="#프로젝트-요약">프로젝트 요약</a> ·
  <a href="#설계-원칙--코드--ai-운영">설계 원칙</a> ·
  <a href="#기술-스택">기술 스택</a> ·
  <a href="#기술-개선">기술 개선</a> ·
  <a href="#전체-구성도">구성도</a> ·
  <a href="#cloudflare-turnstile-대응-구성">Turnstile 대응</a> ·
  <a href="#전체-ai-직원">전체 AI 직원</a> ·
  <a href="#ai-보안">AI 보안</a> ·
  <a href="#공개-범위와-보안-정책">공개 범위</a>
</p>

<p align="center">
  <a href="https://smartstore.naver.com/opengamingworld">
    <img src="https://img.shields.io/badge/Smartstore-오픈게이밍월드-03C75A?style=for-the-badge&logo=naver&logoColor=white" alt="Naver Smartstore 오픈게이밍월드" />
  </a>
  <a href="https://noong2.tistory.com/">
    <img src="https://img.shields.io/badge/Tistory-눙이의 인프라 메모장-F15A24?style=for-the-badge" alt="눙이의 인프라 메모장" />
  </a>
</p>

Smartstore 운영을 위한 AI 직원 조직과 Hermes·Claw3D 연동 구성을 공개 기술 문서로 정리한 저장소다.
이 저장소의 핵심은 특정 쇼핑몰의 영업자료가 아니라, **역할 기반 AI 직원**, **상태 중심 업무 코어**,
**브라우저 자동화 경계**, **이벤트 연결**, **운영 문서화**를 하나의 구조로 설계한 기술적 접근이다.

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>20</strong><br><sub>전체 AI 직원(Smartstore 17 · 블로그 · 보안 · 개인 업무)</sub></td>
      <td align="center"><strong>5</strong><br><sub>표준 직원 문서</sub></td>
      <td align="center"><strong>1</strong><br><sub>DB 정본</sub></td>
      <td align="center"><strong>4</strong><br><sub>보안확인 자동 단계</sub></td>
      <td align="center"><strong>7</strong><br><sub>agy Gemini 계정 수</sub></td>
      <td align="center"><strong>0</strong><br><sub>공개 운영 비밀</sub></td>
    </tr>
  </table>
</div>

## 프로젝트 요약

AI 직원 20명이 다섯 개 영역의 서비스를 운영한다. 모든 영역이 같은 **'코드 + AI 운영'** 원칙을 따른다 —
수집·계산·기록·검증·예약은 코드가 맡고, AI 직원은 코드가 넘긴 판단과 예외만 맡는다.
거래와 업무 상태의 기준 기록은 PostgreSQL에 두고, n8n은 연결·예약·알림만, Slack은 진행 상황과 사용자 결정만 전달한다.

| 영역 | 담당 | 하는 일 | 핵심 기술 |
|:---|:---|:---|:---|
| **[스마트스토어](https://smartstore.naver.com/opengamingworld)** | AI 직원 17명 | 관측·비교 → 등록 → 이행 → 회계 | Django · PostgreSQL · n8n · Hermes |
| **[블로그](https://noong2.tistory.com/)** | Chloe | 기술·교육 글 기획·작성 | Tistory |
| **[개인 업무](docs/TESS.md)** | Tess | 체험단 · 청약 · 이력서 | Chrome 자동화 · k-jobscore · k-skill |
| **[인프라](docs/FLOWMAP.md)** | Mason · Liam | 자동화 · 감시 · 백업 · 배포 | systemd · Docker · Terraform |
| **[AI 보안](#ai-보안)** | Alex | 탐지 · 차단 · 정기 판독 | Suricata · osquery · YARA · Sigma |

- 청약 공고 조회는 [k-skill](https://github.com/NomaDamas/k-skill)(MIT)의 LH·SH 공고 검색 스킬을 참고해 같은 공식 공고 주소를 직접 읽는다.
  채용 공고 점수는 공개 오픈소스 [k-jobscore](https://github.com/wogho/k-jobscore)가 맡는다.
- 공개하지 않는 것: 거래 데이터, 인증정보, 계정 식별자, 고객정보, 판매 채널별 자료, 주문이행 스킬 본문,
  보안 탐지 규칙·차단 목록·점검 항목, 침해 지표(IP 등), 서버를 특정할 수 있는 값.

## 설계 원칙 — 코드 + AI 운영

이 시스템은 **코드가 할 수 있는 일은 코드가, 판단이 필요한 일만 AI가** 하는 '코드 + AI 운영'을 지향한다.
수집·계산·기록·검증·예약·재시도는 결정적인 코드가 맡고, AI 직원은 코드가 넘긴 예외와 판단만 맡는다.
이렇게 나누면 AI 직원 인프라를 아래 다섯 기준으로 최적화할 수 있고, 모든 개선은 전후 수치로 확인한다
([SRE 기록](docs/SRE.md)).

<div align="center">
  <table>
    <tr>
      <td align="center" width="20%"><strong>속도</strong><br><sub>AI는 짧은 판단만<br>나머지는 코드가 즉시</sub></td>
      <td align="center" width="20%"><strong>토큰</strong><br><sub>읽는 양·쓰는 양 최소화<br>계산·기록 JSON은 코드</sub></td>
      <td align="center" width="20%"><strong>효율</strong><br><sub>처리량 유지<br>대기·반복 기동 제거</sub></td>
      <td align="center" width="20%"><strong>품질</strong><br><sub>숫자는 코드가 계산<br>완료 보고는 근거로 검증</sub></td>
      <td align="center" width="20%"><strong>안정성</strong><br><sub>단계별 자동 전환<br>고칠 때마다 재발 감시</sub></td>
    </tr>
  </table>
</div>

| 원칙 | 코드가 하는 일 | AI가 하는 일 | 측정한 효과 |
|---|---|---|---|
| **판⁠단⁠만⁠ ⁠A⁠I** | 후보 검색·순이익 계산·기록 작성·규칙 판정 | 같은 상품인지 등 후보 판정만 답함 | 판정 토큰 **−70%**, 시간 **−79%**, 품질 유지 |
| **읽⁠는⁠ ⁠양⁠ ⁠줄⁠이⁠기** | 스킬을 목차 + 절 파일로 나누고 작업별로 필요한 절만 지정 | 지정된 절만 읽음 | 입력 토큰 −68% |
| **모⁠델⁠·⁠계⁠정⁠ ⁠운⁠영** | 사용량으로 계정 자동 배정, 한도·혼잡·차단 구분 전환, 모델 이름 변경 자동 학습 | 주 모델(Gemini 4 Hydrogen High)로 판단 | 실행 시간 **−60%**, 실행 토큰 **−32%**, 성공률 100% |
| **반⁠복⁠ ⁠기⁠동⁠ ⁠제⁠거** | 묶음 질의·묶음 계산, 자주 도는 작업은 상주 실행기 | — | 감시 1회 106초 → **44초** |
| **근⁠거⁠로⁠ ⁠완⁠료** | 작업 시각·관측·변경 기록을 대조해 상태 전이 | '완료' 보고 | 거짓 완료 차단 |
| **규⁠칙⁠ ⁠승⁠격** | 이미 답이 정해진 판단은 지난 판정을 다시 쓰거나 규칙으로 처리 | 새 유형만 판정 | 전체 AI 사용량 하루 **−41%**, 처리량 유지 |
| **재⁠발⁠ ⁠감⁠시** | 원인 수정과 함께 감시 항목·회귀 시험 추가 | — | 회귀 시험 1,480여 개 통과해야 배포 |

## 기술 스택

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>업무<br/>코어</strong></td>
      <td align="center"><img src="https://cdn.simpleicons.org/python/3776AB" width="32" alt="Python" /><br/><sub>Python</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/django/092E20" width="32" alt="Django" /><br/><sub>Django</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/DRF-A30000?style=flat-square&logo=django&logoColor=white" height="32" alt="Django REST framework" /><br/><sub>DRF</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/postgresql/4169E1" width="32" alt="PostgreSQL" /><br/><sub>PostgreSQL</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/n8n/EA4B71" width="32" alt="n8n" /><br/><sub>n8n</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>웹<br/>화면</strong></td>
      <td align="center"><img src="https://cdn.simpleicons.org/react/61DAFB" width="32" alt="React" /><br/><sub>React</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/typescript/3178C6" width="32" alt="TypeScript" /><br/><sub>TypeScript</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/vite/646CFF" width="32" alt="Vite" /><br/><sub>Vite</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/TOTP%202FA-334155?style=flat-square" height="32" alt="TOTP two-factor" /><br/><sub>TOTP 2단계 인증</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/mermaid/FF3670" width="32" alt="Mermaid" /><br/><sub>Mermaid</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>AI<br/>직원</strong></td>
      <td align="center"><img src="https://img.shields.io/badge/Hermes-111827?style=flat-square&logoColor=white" height="32" alt="Hermes Agent" /><br/><sub>Hermes Agent</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Gemini%204-Hydrogen-4285F4?style=flat-square&logo=google&logoColor=white" height="32" alt="Gemini 4 Hydrogen" /><br/><sub>Gemini 4 Hydrogen</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Copilot-GPT--6%20Luna-000000?style=flat-square&logo=githubcopilot&logoColor=white" height="32" alt="GitHub Copilot GPT" /><br/><sub>Copilot GPT</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Claw3D-6C5CE7?style=flat-square&logoColor=white" height="32" alt="Claw3D" /><br/><sub>Claw3D</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Slack-4A154B?style=flat-square&logo=slack&logoColor=white" height="32" alt="Slack" /><br/><sub>Slack</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>브⁠라⁠우⁠저<br/>보⁠안⁠확⁠인</strong></td>
      <td align="center"><img src="https://img.shields.io/badge/Chrome%2FCDP-4285F4?style=flat-square&logo=googlechrome&logoColor=white" height="32" alt="Chrome CDP" /><br/><sub>Chrome/CDP</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Stage%201-Byparr-7C3AED?style=flat-square" height="32" alt="Byparr" /><br/><sub>1차 Byparr</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Stage%202-Patchright-2EAD33?style=flat-square" height="32" alt="Patchright" /><br/><sub>2차 Patchright</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Stage%203-Gemini%20Browser-4285F4?style=flat-square&logo=google&logoColor=white" height="32" alt="Gemini agy browser" /><br/><sub>3차 Gemini(agy 브라우저)</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Stage%204-Code%20Checkbox-111827?style=flat-square" height="32" alt="Code checkbox" /><br/><sub>4차 코드 체크박스</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>운⁠영<br/>검⁠증</strong></td>
      <td align="center"><img src="https://cdn.simpleicons.org/ubuntu/E95420" width="32" alt="Ubuntu" /><br/><sub>Ubuntu · systemd</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/docker/2496ED" width="32" alt="Docker" /><br/><sub>Docker</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Regression%20Gate-0F766E?style=flat-square" height="32" alt="Regression gate" /><br/><sub>회귀 시험 게이트</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/terraform/844FBA" width="32" alt="Terraform" /><br/><sub>Terraform</sub></td>
      <td align="center"><img src="https://cdn.simpleicons.org/git/F05032" width="32" alt="Git" /><br/><sub>Git</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>AI<br/>보안</strong></td>
      <td align="center"><img src="https://img.shields.io/badge/Suricata-EF3B2D?style=flat-square" height="32" alt="Suricata" /><br/><sub>Suricata</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/auditd-334155?style=flat-square" height="32" alt="auditd" /><br/><sub>auditd</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/osquery-000000?style=flat-square" height="32" alt="osquery" /><br/><sub>osquery</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/YARA-7C3AED?style=flat-square" height="32" alt="YARA" /><br/><sub>YARA</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Sigma-0F766E?style=flat-square" height="32" alt="Sigma · fail2ban" /><br/><sub>Sigma · fail2ban</sub></td>
    </tr>
    <tr>
      <td align="center"><strong>블⁠로⁠그<br/>개⁠인⁠ ⁠업⁠무</strong></td>
      <td align="center"><img src="https://img.shields.io/badge/Tistory-EB531F?style=flat-square" height="32" alt="Tistory" /><br/><sub>Tistory</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/k--jobscore-2563EB?style=flat-square" height="32" alt="k-jobscore" /><br/><sub>k-jobscore</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Chrome%2FCDP-4285F4?style=flat-square" height="32" alt="Chrome/CDP" /><br/><sub>Chrome/CDP</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Slack%20Bot-4A154B?style=flat-square" height="32" alt="Slack 봇" /><br/><sub>Slack 봇</sub></td>
      <td align="center"><img src="https://img.shields.io/badge/Public%20API-0F766E?style=flat-square" height="32" alt="공공 공고 API" /><br/><sub>공공 공고 API</sub></td>
    </tr>
  </table>
</div>

<p align="center">
  <sub>업무 데이터는 DB 정본으로 관리하고, AI 판단·워크플로·브라우저 실행·사람의 승인을 명시적으로 분리한다.</sub>
</p>


### AI 직원별 기술 스택

모든 직원 공통: **Hermes Agent**(Tess는 전용 대화 런타임) · **agy CLI** · **Slack Socket Mode** · **Claw3D 통합 사무실** ·
모든 Gemini 계정이 소진되면 **비상 모델**(agy GPT → agy Claude → Claude → Copilot)로 자동 전환. 숫자 계산은 모든 직원이 공통 계산 도구(코드)를 쓴다.

| 영⁠역 | 직원 | 역할 | 모델 | 주요 기술·도구 |
|:---|:---|:---|:---|:---|
| 스⁠마⁠트⁠스⁠토⁠어 | Olivia | COO · 교차 검증 | GPT-6 Luna | 점검 자료 · 오탐 감사 · 업무 API |
| | Ethan | CTO · 품질 점검 | GPT-6 Luna | 변경 관리 · 기술 지도 · SRE 지표 |
| | Sophia | CFO · 가격 조언 | GPT-6 Luna | 이익 계산 도구 · 경쟁 동향 |
| | Daniel | CSO · 전략 조언 | GPT-6 Luna | 공공데이터 API · 정책 공고 |
| | Mia | 상품 등록·장부 | Gemini 4 Hydrogen | 커머스 API · Chrome/CDP · SEO |
| | Noah | 관측·발굴 | Gemini 4 Hydrogen | Chrome/CDP · Byparr · Patchright |
| | Ava | 경쟁가 2차 판정 | Gemini 4 Hydrogen | 쇼핑 검색 · 판정 도구 |
| | Grace | 상품 트리 | Gemini 4 Hydrogen | Steam 공식 자료 · 장부 API |
| | Mason | 배포·서비스 | Gemini 4 Hydrogen | systemd · Docker · Git |
| | Liam | 백업·복구 | Gemini 4 Hydrogen | 암호화 백업 · rclone · Terraform |
| | Emma | 주문 관제 | Gemini 4 Hydrogen | 커머스 API · 작업함 |
| | Lucas | 이행 모니터링 | Gemini 4 Hydrogen | 계정 상태 점검 · 세션 임대 |
| | James | 주문 이행 | Gemini 4 Hydrogen | Chrome/CDP · 보안확인 4단계 |
| | Leo | 고객 전달 | Gemini 4 Hydrogen | 메일 발송 · 전달 확인 |
| | Nora | 원장·원가 | Gemini 4 Hydrogen | 회계 웹 · 월 마감 |
| | Henry | 정산·세금계산서 | Gemini 4 Hydrogen | 정산 API · 입금 대조 |
| | Ella | 원본 분류 | Gemini 4 Hydrogen | 장부 표준화 · 승인 CSV |
| 블⁠로⁠그 | Chloe | 기술·교육 블로그 | Gemini 4 Hydrogen | Tistory · SEO 추적 |
| A⁠I⁠ ⁠보⁠안 | Alex | 보안·용량 점검 | Gemini 4 Hydrogen | Suricata · osquery · YARA · Sigma |
| 개⁠인⁠ ⁠업⁠무 | Tess | 체험단·청약·이력서 | Gemini 4 Hydrogen | Chrome/CDP · k-jobscore |

<details open>
<summary><strong>계층별 기술과 설계 포인트</strong></summary>

**업무 코어·데이터**

| 계층 | 기술 | 설계 포인트 |
|---|---|---|
| 백⁠엔⁠드⁠·⁠A⁠P⁠I | **Django 5.2 LTS + DRF** | 모듈형 단일 백엔드, 범용 SQL 대신 역할별 업무 단위 API만 AI에 노출 |
| 정⁠본⁠ ⁠D⁠B | **PostgreSQL** | 주문·이행·정산·감사 이력의 정본. 유니크·`CHECK`·상태 전이로 중복과 잘못된 전이를 DB에서 막음 |
| 워⁠크⁠플⁠로 | **n8n** | 예약·외부 연결·Slack/메일 알림만. 거래 상태의 정본이 아님 |
| 계⁠산⁠기 | **공통 계산 도구(`ss-margin`)** | 순이익·환산은 이 도구만 계산 — AI 직원은 숫자를 직접 계산하지 않음, 묶음 계산 지원 |
| 웹⁠ ⁠화⁠면 | **React + TypeScript + Vite** | 모니터링·상품 장부(100개씩 페이지)·회계·작업 상태, TOTP 2단계 인증 |

**AI 직원·모델**

| 계층 | 기술 | 설계 포인트 |
|---|---|---|
| 직⁠원⁠ ⁠런⁠타⁠임 | **Hermes Agent** | 직원 프로필을 독립 실행 단위로(Smartstore 17 · Chloe · Alex), 역할 문서·스킬·세션·인계 분리. Tess는 전용 대화 런타임 |
| 실⁠무⁠ ⁠모⁠델 | **agy · Gemini 4 Hydrogen High** | 16명의 주 모델. 계정 풀을 사용량으로 자동 배정, 혼잡 때만 Medium, 모델 이름 변경 자동 학습 |
| 지⁠휘⁠본⁠부⁠ ⁠모⁠델 | **GitHub Copilot · GPT-6 Luna** | 지휘본부 4명의 주 모델. 실패하거나 한도에 걸리면 Gemini로 전환 |
| 비⁠상⁠ ⁠모⁠델 | **agy GPT → agy Claude → Claude → Copilot** | 모든 Gemini 계정이 소진됐을 때만 차례로 사용. 실행마다 맨 위 단계부터 다시 골라 스스로 복귀 |
| 운⁠영⁠ ⁠화⁠면 | **Claw3D + Kanban + WebSocket** | 직원 레지스트리·세션·작업 카드·인계 상태 |
| 결⁠정⁠ ⁠게⁠이⁠트 | **Slack Socket Mode** | 진행·예외·사용자 결정. 키·이메일 원문·결제정보는 메시지에 넣지 않음 |

**브라우저·보안확인**

| 단계 | 기술 | 설계 포인트 |
|---|---|---|
| 기⁠본⁠ ⁠관⁠측 | **Chrome/CDP + `ss-*` 도구** | 역할별 전용 세션. 보안확인을 감지하면 코드 요청을 멈추고 탭·작업 위치를 보존 |
| 1⁠차 | **Byparr** | 격리 브라우저로 같은 공개 페이지의 구조화 데이터 확인. 성공하면 회차의 남은 페이지도 Byparr |
| 2⁠차 | **Patchright** | 전용 프로필 격리 브라우저. 확인 위젯은 실제 마우스 이벤트로 최대 3번, 그림 문제면 누르지 않음 |
| 3⁠차 | **agy 브라우저 · Gemini 4 Hydrogen** | 기존 탭의 단순 확인 요소만 처리, 코드가 페이지를 재검증 |
| 4⁠차 | **코드 체크박스** | 확인 위젯을 코드가 직접 처리, 같은 탭에 상품 제목·가격이 보이면 통과 |
| 전⁠환⁠·⁠감⁠시 | **Python watcher + systemd + 상태 기록** | 단계 전환·정확한 커서 재개. 실패·안전 중단만 별도 알림 |

**운영·검증·보안**

| 계층 | 기술 | 설계 포인트 |
|---|---|---|
| 서⁠비⁠스⁠ ⁠운⁠영 | **Ubuntu · systemd · Docker** | 서비스별 책임·재기동 경계 분리, 자주 도는 작업은 상주 실행기(Django 한 번 기동, 회차마다 fork) |
| 배⁠포⁠ ⁠관⁠문 | **Django test runner + `ss-selftest`** | 가격 계산·알림 분류·인계 상태·지난 사고 재현 시험 1,480여 개 — 실패하면 배포 차단, 알림 문구 원본과 운영 워크플로 불일치도 실패 |
| 감⁠시⁠·⁠알⁠림 | **systemd timer + JSON Lines outbox + Node.js 알림 렌더러** | 장기 대기·관측 중단·계정 차단 경고, 사건별 Slack 스레드, 인프라 채널엔 최종 실패만 |
| A⁠I⁠ ⁠완⁠료⁠ ⁠검⁠증 | **업무 도구 단계 검사 + 근거 대조** | 작업 시각·관측·변경 기록 같은 근거가 없으면 '완료'를 거부 |
| 데⁠이⁠터⁠ ⁠처⁠리 | **orjson · 자체 Rust 부품(PyO3)** | 관측 JSON 2만 줄 검사와 읽기 1.5초 → 0.5초(결과 불일치 0). 측정에서 이득이 확인된 계산 구간만 Rust로 교체 |
| 상⁠태⁠ ⁠파⁠일 | **임시 파일 교체 + 파일 잠금** | 쓰는 도중 끊겨도 깨지지 않게 다 쓴 뒤 교체하고, 함께 쓰는 파일은 잠금으로 보호 |
| 보⁠안⁠ ⁠갱⁠신 | **자동 갱신 도구 + 백업 관문** | 백업 확인 → 사본에서 시험 → 적용 → 확인 → 실패하면 자동 되돌림. 재부팅은 사람만 실행 |
| A⁠I⁠ ⁠응⁠답⁠ ⁠점⁠검 | **매일 실제 경로로 질문** | 직원 20명이 업무와 같은 경로로 답하는지 매일 확인하고 무응답이면 이름과 함께 알림 |
| 문⁠서⁠ ⁠이⁠력 | **Git(비공개 저장소)** | 운영 정본·결정 기록 버전 관리, 동기화 지연 감시 |
| 재⁠해⁠ ⁠복⁠구 | **Terraform** | 서버 재구성 정의를 주기적으로 생성 |
| 공⁠공⁠ ⁠데⁠이⁠터 | **공공데이터포털·정책 공고 API** | 전략 담당 AI는 읽기만, 신청·계약은 사람 |

**AI 보안**

| 계층 | 기술 | 설계 포인트 |
|---|---|---|
| 네⁠트⁠워⁠크 | **Suricata** | 네트워크 침입 탐지(IDS), 자원 상한을 둔 상시 감시 |
| 호⁠스⁠트⁠ ⁠감⁠사 | **auditd · osquery** | 커널 감사 기록, 호스트 상태 정기 질의 |
| 파⁠일⁠·⁠로⁠그 | **YARA · Sigma** | 악성 파일 패턴, 로그 탐지 규칙을 서버 안에서 평가(규칙마다 양성·음성 자체 시험) |
| 접⁠근⁠ ⁠차⁠단 | **fail2ban · nftables** | 반복 공격 차단, 공개 차단 목록, 지역 단위 접근 제한 |
| A⁠I⁠ ⁠판⁠독 | **Alex(Hermes)** | 수집은 코드, 판독·요약은 AI, 차단·정리는 사람 승인 뒤 |

**블로그·개인 업무**

| 계층 | 기술 | 설계 포인트 |
|---|---|---|
| 블⁠로⁠그 | **Tistory + Chloe(Hermes)** | 글 기획·작성·옛 글 개편, 검색 노출 추적 |
| 채⁠용⁠ ⁠공⁠고 | **k-jobscore(공개 오픈소스)** | 수집·상세 확인·적합도 점수를 코드로, 결과는 업무 웹 이력서 탭 |
| 체⁠험⁠단⁠·⁠설⁠문 | **Chrome/CDP + 규칙 코드** | 옵션 선택은 규칙 코드, 규칙 밖이면 신청하지 않고 사유 기록 |
| 청⁠약⁠ ⁠공⁠고 | **LH·SH 공식 공고 목록** | [k-skill](https://github.com/NomaDamas/k-skill) `lh-notice-search`·`sh-notice-search`가 쓰는 공식 주소를 직접 읽음. 접수중만, 신청 기간은 코드가 오늘과 비교 |
| 대⁠화 | **Slack 봇 + 통합 사무실** | 대화는 계획 모드, 실행은 정해진 작업 서비스 |

</details>

## 기술 개선

'코드 + AI 운영' 원칙을 실제 운영에 적용한 대표 개선이다. 모든 수치는 같은 업무 구간의 전후 비교이며,
측정 방법과 사원별 수치는 [`docs/SRE.md`](docs/SRE.md)에 있다.

| 개선 | 기준 | 전 | 후 | 변화 |
|---|---|---|---|---|
| AI는 판정만·기록과 계산은 코드 | 토큰(판정 1건) | 262K | 79K | **−70%** |
| 〃 | 속도(판정 1건 중앙값) | 10.7분 | 2.2분 | **−79%** |
| 스킬 절 분리 | 토큰(입력) | 205K | 65K | −68% |
| 주 모델 Gemini 4 Hydrogen | 속도(실행 1회 중앙값) | 155초 | 62초 | **−60%** |
| 〃 | 토큰(실행 1회 중앙값) | 82.5K | 55.9K | **−32%** |
| 〃 | 효율(시간당 총 토큰) | 673K | 406K | −40% |
| 감시 묶음 질의·묶음 계산 | 속도(감시 1회) | 106초 | 44초 | **−58%** |
| 상주 실행기(1·5·10분 작업) | 효율(10분당 CPU) | 약 34초 | 20.9초 | −38% |
| 보안확인 2차 Patchright | 속도(페이지 중앙값) | 약 21~50초(1차) | 4.9초 | 대체 경로 확보 |
| 경쟁가 비교 판매 실적 우선 | 품질(판매 상품 비교 간격) | 중앙 19.4시간 | 6시간 이내 | 판매 상품 먼저 |
| 묶음 판정 누락 재요청 | 품질(빠진 상품) | 3.1% 방치 | 자동 재요청 | 누락 0 목표 |
| 등록 묶음 실행·판정 재사용 | 토큰(전체 하루) | 69.8M | 41.2M | **−41%** |
| 관측 JSON 검사(Rust 부품) | 속도(2만 줄) | 1.5초 | 0.5초 | **−67%** |

- 언어 교체(Python → Rust)도 측정으로 판단했다. 정기 작업 실행 시간의 89.6%가 네트워크·브라우저·AI 응답 대기라 전체 교체는 하지 않고,
  CPU 계산이 몰린 JSON 검사 구간만 Rust 부품으로 바꿨다.
- 품질 지표(성공률·판정 무효율·회귀 시험)는 모든 개선에서 유지되는지 함께 확인했다.

## 아키텍처 원칙

<div align="center">
  <img src="https://img.shields.io/badge/01-State%20First-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="State first" />
  <img src="https://img.shields.io/badge/02-Scoped%20Tools-6C5CE7?style=for-the-badge" alt="Scoped tools" />
  <img src="https://img.shields.io/badge/03-Execution%20Boundary-0F766E?style=for-the-badge" alt="Execution boundary" />
  <img src="https://img.shields.io/badge/04-Reconcile%20Failures-B45309?style=for-the-badge" alt="Reconcile failures" />
</div>

<div align="center">
  <sub>상태를 먼저 기록하고, 도구를 좁게 노출하며, 실행과 판단을 분리하고, 실패를 재조정한다.</sub>
</div>

### 1. AI 판단과 거래 정본의 분리

AI 직원은 판단·해석·인계·예외 설명을 담당한다. 주문 상태, 금액, 외부 식별자, 작업 임대,
정산 결과는 PostgreSQL에 저장한다. 대화 이력이나 Kanban 카드만으로 완료·결제·발송을 확정하지 않는다.

### 2. 업무 단위 도구만 AI에 노출

AI 직원에게 범용 SQL이나 무제한 셸 권한을 주지 않고, 다음과 같은 업무 단위 경계를 사용한다.

- 주문 조회와 상태 확인
- 상품·가격 관측 기록
- 작업 큐 생성과 인계
- 주문 이행 준비·확정·결과 대조
- 배송·회계·감사 기록 연결
- Slack 보고와 사용자 결정 요청

### 3. 브라우저 실행과 run 판단의 분리

브라우저 worker는 화면을 읽고 정해진 행동을 수행한다. Hermes 직원은 실행 결과를 해석해 계속 진행할지,
중단할지, 예외로 전환할지 판단한다. 두 계층을 분리해 화면 자동화 변경이 업무 정책 전체를 바꾸지 않도록 한다.

### Cloudflare Turnstile 대응 구성

정상 관측 중 Cloudflare Turnstile 보안확인이 감지되면 현재 요청을 중단하고 기존 브라우저 세션,
열린 탭, 정확한 작업 위치를 보존한다. 접근 계층은 같은 페이지의 필수 데이터를 아래 순서로 복구한다.

```mermaid
flowchart TD
    RUN[일반 브라우저 관측] --> DETECT{Turnstile 감지?}
    DETECT -->|아니요| DATA[공통 결과 계약으로 기록]
    DETECT -->|예| PAUSE[현재 요청 중단<br/>열린 탭과 정확한 작업 위치 보존]

    PAUSE --> B[1차 Byparr<br/>격리 브라우저에서 같은 공개 URL 읽기]
    B -->|필수 데이터 확인| ROUND[현재 회차의 남은 페이지도 Byparr로 처리<br/>다음 정각 회차는 기존 브라우저로 시작]
    B -->|확인 실패| P[2차 Patchright<br/>격리 브라우저·같은 공개 URL 읽기]
    P -->|필수 데이터 확인| ROUND2[현재 회차의 남은 페이지도 Patchright로 처리]
    P -->|확인 실패| G[3차 agy 브라우저 · Gemini 4 Hydrogen<br/>기존 화면 시각 복구]
    G -->|확인 실패| H[4차 코드 체크박스<br/>확인 위젯을 실제 마우스 이벤트로 클릭]
    G -->|통과 후 재검증| DATA
    H -->|통과 후 재검증| DATA
    H -->|실패| STOP[안전 중단<br/>커서 저장·다음 회차 재개]
    ROUND2 --> DATA

    ROUND --> DATA
```

| 단계 | 실행 경계 | 성공·전환 기준 |
|---|---|---|
| **1차 Byparr** | 기존 탭과 분리된 격리 브라우저 | 같은 URL에서 필수 데이터를 검증한다. 성공하면 남은 회차도 이 경로로 읽고, 다음 정각 회차는 기존 브라우저로 시작한다 |
| **2차 Patchright** | 기존 탭과 분리된 격리 브라우저 | 1차 실패 뒤 같은 URL에서 필수 데이터를 검증한다. 성공하면 남은 회차도 이 경로로 읽는다 |
| **3차 agy 브라우저 · Gemini 4 Hydrogen** | 기존 브라우저 탭 | 2차 실패 뒤 보이는 단순 확인 요소만 처리한다. 성공 문구 뒤 코드가 페이지 데이터를 다시 검증한다 |
| **4차 코드 체크박스** | 기존 브라우저 탭 | 3차 실패 뒤 코드가 확인 위젯을 직접 누른다(그림 문제면 누르지 않음). 같은 탭에 상품 제목·가격이 보이면 통과 |

네 단계는 같은 결과 계약을 사용한다. 대부분은 1차가 처리하고, 1차가 막혀도 관측이 멈추지 않도록 같은 격리 방식의 2차(Patchright)가 바로 이어받는다. 상품 페이지는 제목·가격·재고·지역 조건·에디션을,
목록 페이지는 정확한 쿼리와 상품 링크를 검증한다. 기존 탭은 3·4차가 아닌 동안 이동·새로고침·
클릭·새 탭 생성을 하지 않으며, 처리가 끝난 보안확인 탭은 닫는다(탭 누적으로 브라우저가 강제 종료되던 문제 방지). 반복 보안확인, 1차 백엔드 연속 차단, 계정 상태 이상은 안전 중단 조건으로
취급하고, 이미 모은 결과와 정확한 목록·상품 위치를 저장한다. 진행 단계는 집계 알림에 갱신하며 전체 실패·
안전 중단·계정 이상처럼 사람이 확인할 사건만 별도로 알린다.

공개 문서에는 외부 사이트·판매처 이름, 상품·계정 식별자, 접속 주소·포트, 세션 값, 상태 파일 경로,
인증정보와 실제 운영 기록을 포함하지 않는다.

### 4. 중복 실행과 부분 실패를 기본값으로 처리

외부 지출이나 웹 화면 조작은 DB 트랜잭션과 동시에 확정할 수 없다. 따라서 다음을 기본 설계로 둔다.

- 외부 주문·결제·메일 식별자를 저장하고 재개 시 대조
- 작업 임대와 세대 번호로 동시 실행 차단
- `prepare / commit / reconcile` 단계 분리
- 확정 상태와 결과 불명 상태 분리
- DB 유니크 제약과 허용 상태 전이로 두 번째 확정 실행 차단
- outbox 사건으로 외부 알림을 재전달
- 마지막 성공 시각을 기록하고 서버 밖 감시로 중단을 탐지

## 전체 구성도

```text
                           사용자
                             |
                             v
                    +-------------------+
                    | Claw3D 3D Office  |
                    +---------+---------+
                              |
                              | WebSocket
                              v
                    +-------------------+
                    | Hermes Adapter    |
                    | 직원 레지스트리   |
                    +---------+---------+
                              |
             +----------------+----------------+
             |                                 |
             v                                 v
   +---------------------+          +---------------------+
   | Hermes 프로필       |          | 직원 작업공간       |
   | profiles/ss-*       |          | workspace-ss-*      |
   | 표시 메타데이터     |          | 역할 문서와 규칙    |
   +---------------------+          +---------------------+
             |                                 |
             +----------------+----------------+
                              |
                              v
                    +-------------------+
                    | 업무 스킬 연결    |
                    | 민감 스킬은 비공개 |
                    +-------------------+
```

### 런타임 관계

1. Claw3D는 Hermes Adapter의 직원 레지스트리에서 직원 ID·표시명·역할을 조회한다.
2. Hermes 프로필은 직원별 런타임 식별자와 모델·세션 설정을 관리한다.
3. `workspace-ss-*`는 `IDENTITY.md`, `SOUL.md`, `AGENTS.md`, `TOOLS.md`, `USER.md`를 제공한다.
4. 직원 문서는 역할·허용 범위·중단 조건·인계선을 선언한다.
5. 민감 스킬은 서버 로컬에서만 연결하며 이 저장소에는 본문 대신 공개 요약만 둔다.

### 0.7.2 현재 가동 구성도

`project.md`의 0.7.2 기준 실제 가동 구조를 공개 범위에 맞게 요약하면 다음과 같다.
n8n은 정기 실행과 연결을 만들고, 업무 웹이 정본 DB와 직원 작업함을 연결한다.
브라우저 작업은 직원 전용 Chrome 세션과 `ss-*` 업무 도구로 분리한다. 원본 웹훅 주소·인증정보·운영 경로는 공개하지 않는다.

```mermaid
flowchart TD
    NAPI[네이버 커머스 API] <--> WEB
    N8N[n8n 예약·연결·알림] -->|정기 업무 키| WEB[업무 웹 Django 창구]
    WEB <--> DB[(PostgreSQL 업무 DB)]
    WEB -->|작업함| EMP[Hermes AI 직원 · Smartstore 17인]
    EMP -->|업무 단위 도구| TOOLS[ss-* 업무 도구]
    TOOLS --> CHROME[직원 전용 Chrome·CDP]
    CHROME --> EXT[승인된 외부 업무 화면]
    TOOLS --> OBS[비민감 관측 outbox]
    OBS -->|주기 수집| WEB
    WEB --> UI[업무 웹 화면·사용자]
    EMP <--> SLACK[Slack 팀 채널·DM]
    SLACK <--> USER[사용자 결정·인증 대기]
    WATCH[서비스·업무 감시] --> ALERT[n8n 알림 흐름] --> SLACK
    DB --> PACK[지휘본부 점검 자료]
    PACK --> HQ[COO·CTO·CFO·CSO]
    HQ --> AUDIT[오탐 판단·감사 기록]
    AUDIT --> WEB
```

### 0.7.3 상품·경쟁가 흐름과 오탐 감사

상품 정보 관측과 네이버 경쟁가 비교는 관측 outbox로 모은 뒤 공통 장부 판정과
자동 검증을 거친다. 플랫폼팀은 판정 결과를 확인해 상품 상태를 반영하고,
지휘본부는 검색 근거와 의심 사건을 별도 감사 자료로 대조한다. 공개 레이어에는
상품번호·판매자·가격 원문·검색 원본·내부 파일 경로를 포함하지 않는다.

```mermaid
flowchart LR
    CATALOG[상품 정보 관측 주기] --> OBS[(관측 outbox)]
    MARKET[네이버 경쟁가·신규 후보 비교] --> OBS
    OBS --> LEDGER[공통 장부 판정·마진 규칙]
    VERIFY[자동 검증·재검색 조건] --> OBS
    LEDGER --> PLATFORM[플랫폼팀 상품 상태 반영] --> STORE[스마트스토어]
    OBS --> EVIDENCE[지휘본부 감사 자료]
    EVIDENCE --> COO[COO 근거 대조]
    COO --> REVIEW[오탐·미탐 판단 기록]
    REVIEW --> AUDITS[업무 웹 품질 화면]
    USERREPORT[사용자 제보] --> OBS
```

## 업무 데이터 흐름

> **작업 흐름 지도(공개 요약)** — 운영 서버는 매일 정기 작업 → 서비스 → 코드 → 기록 → AI 사원의 연결을 코드로 다시 그린다.
> 그중 공개 가능한 단계만 허용 목록으로 골라 [`docs/FLOWMAP.md`](docs/FLOWMAP.md)에 그림 세 장(상품·판매 흐름 / 감시·알림·보고 / Tess)으로 정리했다.
> 파일·서비스 이름, 경로, 주소, 외부 사이트 이름은 넣지 않으며, 주문 이행·회계는 한 칸으로 접었다.

아래는 구현체와 교체 가능한 계층 계약을 설명하는 공개 논리 흐름이다.
현재 서버의 가동 경로와 실행기 구성은 위의 **0.7.2 현재 가동 구성도**가 우선한다.

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>01<br>Ingest</strong><br><sub>외부 API·n8n<br>조회·중복 제거</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>02<br>Decide</strong><br><sub>Django·PostgreSQL<br>상태 전이·승인</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>03<br>Execute</strong><br><sub>Hermes·Browser worker<br>prepare / commit</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>04<br>Reconcile</strong><br><sub>outbox·감사 이력<br>결과 대조</sub></td>
    </tr>
  </table>
</div>

```mermaid
flowchart TD
    N[네이버 커머스 API]
    N8[n8n: 예약 트리거·Slack·메일·외부 연결] -->|주기 호출| API[Django 업무 API: 조회 위치·중복 제거·상태 전이]
    API <--> N
    API <--> DB[(PostgreSQL: 정본·작업표·정책·전이표·제약·하트비트)]
    API -->|사건| H[Hermes AI 사원 17역할: 판단·대응]
    H -->|업무 단위 도구만| API
    H -->|run 단위 판단| BR[브라우저 실행: 전역 임대 1개·주문 P0]
    BR --> SK[실행 workflow: prepare / commit / reconcile]
    SK --> BR --> API
    API -->|outbox 사건| N8
    N8 --> SL[Slack: 주문 채널·예외 채널·일일 요약]
    SL -->|사용자 결정| N8 --> API
    DB --> KB[Claw3D Kanban]
    DB --> UI[웹 화면]
    HC[서버 밖 감시] -.->|마지막 조회 성공 시각| API
```

### 계층별 책임

| 계층 | 책임 | 하지 않는 일 |
|---|---|---|
| 외부 커머스 API | 주문·상품·정산 정보 제공 | 내부 상태의 유일한 정본 역할 |
| n8n | 예약, polling, 연결, 알림, 사건 생성 | 결제 판단과 거래 상태 보관 |
| Django API | 업무 규칙, 상태 전이, 권한, 작업 임대, outbox | 브라우저 화면을 직접 해석 |
| PostgreSQL | 상태·금액·식별자·감사 이력의 정본 | AI 판단을 대신 수행 |
| Hermes | 역할별 판단, 결과 해석, 인계, 예외 보고 | 범용 DB 직접 조작 |
| Browser worker | 화면 관측과 브라우저 행동 | 전체 업무 정책 결정 |
| Slack | 진행상황, 예외, 사용자 결정 | 비밀값·원문 고객정보 저장 |
| Claw3D/Kanban | 운영 시각화와 작업 관리 | 거래 정본 저장 |

### 사건 알림 경로

운영 런타임·프록시·heartbeat·배치는 공통 기록기(`ss_alert.py`)를 호출해 사건을
JSON Lines outbox에 append한다. 별도 전송기(`ss_alert_watch.py`)는 cursor와 quiet
상태를 관리하면서 새 사건만 묶어 자동화 웹훅으로 보내고, 후속 워크플로가 팀 알림으로
전달한다. 웹훅 자격증명, workflow·credential DB, 실제 로그와 상태 파일은 공개 범위에서
제외한다. 공개 구현은 [`infra/alerts`](infra/alerts/)에 정리했다.

외부 사이트에서 확인 화면이 나타나면 코드 관측을 멈추고 열린 탭을 자동 감시기에 넘긴다.
감시기가 처리하면 중단된 관측을 같은 지점부터 재개하고, 처리하지 못하면 인프라 담당에게
알린다. 이 사건의 진행 알림은 담당 팀 채널에서 사건별 한 스레드로 묶는다.

<p align="center">
  <img src="docs/assets/n8n/ssAlertsToMason1.png" alt="통합 알림 라우팅 n8n 흐름" width="100%">
</p>

### n8n 워크플로 구성도

운영 중인 n8n 워크플로는 대부분 같은 모양이다: **예약 트리거 → 업무 API에 작업 키 전달 → 결과 확인 → 실패 시
인프라팀 알림 → 알림 전달 확인.** 업무 판단은 업무 API 뒤의 AI 직원이 하고, n8n은 시각과 연결만 맡는다.
워크플로별 구성도는 [`docs/N8N.md`](docs/N8N.md)에 모았다.

| 구분 | 워크플로 | 주기 | 담당 |
|:---|:---|:---|:---|
| 주문·영업 | 주문 조회 | 1분마다 | Emma |
| | 네이버 가격 비교 | 2시간마다 | Ava |
| | 새 상품 발굴 연쇄 | 5분마다 확인 | Noah |
| | 신규 후보 비교 | 발굴 라운드 직후 | Ava |
| 플랫폼 | 플랫폼 장부 갱신 | 3시간마다 | Mia |
| | 등록 후보 등록 | 5분마다 확인 · 묶음 | Mia |
| 회계·지휘본부 | 회계팀 정기 업무 | 월초 · 월 마감 · 연간 신고 | Henry · Nora |
| | COO 일일 점검 | 매일 17:00 | Olivia |
| | CTO 일일 점검 | 매일 17:00 | Ethan |
| | CFO 주간 조언 | 월요일 17:00 | Sophia |
| | CSO 주간 보고 | 월요일 17:00 | Daniel |
| 인프라·알림 | 일일 백업·복원 점검 | 매일 05:00 | Liam |
| | 재해 복구 Terraform | 3일마다 04:00 | Liam |
| | 통합 알림 라우팅 | 알림 수신 시 | 팀별 분기 → 응답 확인 |

### 운영 웹 프런트엔드

장부형 업무 웹의 공개용 React·TypeScript·Vite 소스를 `frontend/`에 정리했다.
회계 장부, 가격 계산기·정책, 보낸 메일 화면과 상대 경로 API 계약을 포함하며,
운영 API·인증정보·원본 상품/주문/고객/금융 데이터·외부 판매 채널 식별자는 포함하지 않는다.
화면 예시는 실제 값과 날짜를 비식별화해 UI 구조만 보여준다.


### 주문·이행·메일 운영

최근 서버 변경에서 추가된 주문 관제, 이행 상태, 고객 전달, 메일 전달 상태의
공개 가능한 계약을 [`docs/operations/order-fulfillment-mail.md`](docs/operations/order-fulfillment-mail.md)에
정리했다. 유일 제약과 실행 임대, 중복 결제 방지, 암호화 키 보관·폐기, 가림 값,
관리자 권한 게이트, 메일 전달·수신확인 상태를 설명하되 외부 판매 채널 식별자와
계정·주문·고객 원문은 공개하지 않는다.

공개 프런트엔드의 `보낸 메일` 탭은 수신자·키를 가림 값으로만 표시하고, 전달 상태와
수신확인 시각을 운영자가 확인하는 화면 계약만 제공한다. 실제 메일 원문과 전달
자격증명은 서버 런타임에만 존재한다.

회계 장부의 기간별 요약, 자료 상태, 이행 인계·카드 대조, 예상 수익과 문서함 경계는
[`docs/operations/accounting-reconciliation.md`](docs/operations/accounting-reconciliation.md)에
정리했다. 실제 금융자료와 외부 채널 식별자는 운영 서버에만 남긴다.

상품 변동·오탐 내역 화면은 읽기 전용 공개 계약으로 반영했다. 사원별 모델 라벨과 연결 스킬 이름은
[`docs/operations/employee-skill-catalog.md`](docs/operations/employee-skill-catalog.md)에,
사원별 실제 스킬은 아래 [사원 스킬](#사원-스킬) 절에 있다. 상품 제외·사용자 대기·오탐/미탐·증거 품질 규칙은
[`docs/operations/ledger-quality.md`](docs/operations/ledger-quality.md)에 정리했다.
공개 요약으로 둔 스킬의 원문과 운영 자료는 공개하지 않는다.

### AI 모델·계정 구성

현재 가동 구성을 모델 제공자와 역할별로 나누면 다음과 같다. 계정 이메일·인증 정보는 공개하지 않고,
계정 별칭과 역할 배정 구조만 공개한다. 아래는 업무 웹의 'AI 사원·모델' 화면이다 — 사원 → 계정 실시간 연결(5초마다)과
계정별 주간·5시간 사용량을 보여 준다(계정은 A~G로 바꾸고 사용량은 지웠다).

<p align="center">
  <img src="docs/assets/ai-staff-model.png" alt="AI 사원·모델 화면: 사원별 계정 실시간 연결과 계정 사용량" width="100%">
</p>

```mermaid
flowchart TD
    HQ[지휘본부 4명<br/>COO · CTO · CFO · CSO] --> CP[GitHub Copilot<br/>GPT-6 Luna]
    CP -. 실패·한도 .-> G
    OPS[실무·지원 13명<br/>플랫폼 · 영업 · 이행 · 회계 · 경리 · 인프라] --> G[agy<br/>Gemini 4 Hydrogen High]
    G --> PLAN[컨텍스트 감시기<br/>주간·5시간 사용량으로 계정 자동 배정]
    PLAN --> POOL[계정 풀 7개]
    G -- 서버 혼잡 --> STEP1[다른 계정으로 순환]
    STEP1 -- 한 바퀴 모두 혼잡 --> STEP2[같은 모델 Medium으로 잠시 낮춤]
    STEP2 -- 계속 실패 --> E1[agy GPT]
    G -- 모든 계정 한도 소진 --> E1
    E1 -- 실패·한도 --> E2[agy Claude]
    E2 -- 실패·한도 --> E3[Claude<br/>초기화가 가까운 계정부터]
    E3 -- 실패·한도 --> E4[Copilot GPT<br/>마지막 단계]
    G -- 계정 확인 요구 --> STEP5[백업 계정 + 사용자 확인 알림]
    POOL --> USAGE[10분 주기 사용량 확인<br/>한도 부족·소진·차단·회복 알림]
```

- Smartstore AI 직원은 17명이며, 기본 모델 배정은 **Copilot 4명 + Gemini 13명**이다.
- 실무 사원의 주 모델은 **Gemini 4 Hydrogen High**다. Medium은 서버 혼잡 때 잠시 낮추는 단계로만 쓰고 주 모델로 쓰지 않는다.
- agy가 모델 ID를 예고 없이 바꿔도 실행기가 거절 오류에서 같은 단계의 새 ID를 배워
  다시 실행하고, 교체 도구가 설정·예약 작업·새 계정 틀까지 한 번에 바꾼다. 주 모델 자리가 Medium·Low면 경고한다.
- Gemini 계정은 사원별로 고정하지 않는다. **컨텍스트 감시기**가 계정별 주간·5시간 사용량을 보고 배정하며,
  남은 사용량이 10% 이하인 계정은 예비로 돌린다. 쓰지 않는 계정은 표시해 배정·사용량 조회·감시에서 뺀다.
- **사용량 한도(quota)·서버 혼잡(503)·계정 차단(제공자 계정 확인 요구)을 구분**한다. 한도와 차단은 다른 계정으로 바로 넘기고,
  혼잡은 계정 순환 → 같은 모델의 낮은 단계 → 비상 모델 순서로 내려간다. 모든 계정의 Gemini가 소진되면 비상 모델에서 바로 시작한다.
- 비상 모델은 **agy GPT → agy Claude → Claude → Copilot** 순서다. 한 단계가 실패하면 다음 단계로 넘어가고, 한도가 풀리면 위 단계로 스스로 돌아온다.
- 계정 차단은 '조회 실패'로 묻히지 않게 긴급 알림으로 올리고, 사용자가 할 확인 절차를 함께 보낸다. 확인이 끝나면 자동으로 배정에 돌아온다.
- 주문 이행은 멈추지 않는 것을 원칙으로 한다. 혼잡·한도로 실패하면 5분·15분·이후 30분마다 무제한
  다시 넣고, 감시기가 빠진 이행 작업을 스스로 다시 넣는다. 다시 실행은 처음부터가 아니라 기록된 단계부터 이어서 한다.
- 비상 모델에는 Gemini용 업무 지침을 고치지 않고 **모델별 보충 지침**만 앞에 붙인다.
- 대화형 직원(블로그·보안·개인 업무)도 고정 계정이 막히면 다른 계정으로 넘기고, 풀리면 원래 계정으로 돌아온다.

#### 컨텍스트 감시기

사원마다 계정을 고정하지 않고, 컨텍스트 감시기가 사용량을 보고 사원을 계정에 배정한다. 사용량 수집(10분마다) 직후 다시 계산하고,
사원 실행은 매번 최신 배정을 읽는다(실행 중인 작업은 시작한 계정으로 끝낸다).

| 항목 | 방식 |
|:---|:---|
| **계⁠정⁠ ⁠여⁠력** | (주간 남은 양 − 비상 잔여 10%) ÷ 주간 초기화까지 남은 시간 — 곧 초기화돼 버려질 사용량이 많은 계정부터 쓴다 |
| **사⁠원⁠ ⁠수⁠요** | 최근 24시간 계정 풀 사용 속도 × 그 사원의 토큰 비중 |
| **배⁠정** | 주문 흐름은 한 계정에 모아 여력이 가장 큰 계정에, 나머지는 수요 큰 사원부터 — 영업팀은 주문 흐름 계정을 피해 한 계정이 막혀도 주문은 계속 |
| **제⁠외** | 주간 10% 이하(비상 잔여), 5시간 15% 미만, 사용량을 30분 넘게 모르는 계정 |
| **전⁠환** | 자주 옮기지 않는다(1시간 안에 바꿨거나 여력이 남으면 유지). 버려질 사용량이 크면 한 번에 한 사원만 옮긴다 |
| **예⁠측** | 지금 속도로 72시간을 굴려 '모든 계정이 비상 잔여만 남는 시각'과 '모두 소진 시각'을 계산해 감시 항목으로 알린다 |

**SRE와의 관계** — 컨텍스트 감시기는 AI 직원 인프라의 용량 관리다. 사용량 한도를 서비스 수준 지표처럼 재고,
비상 잔여 10%를 오류 예산처럼 남겨 두며, 소진 시각 예측으로 장애 전에 알린다. 모델 전환·계정 추가 같은 개선의
효과(주간 사용량 소모율 등)도 같은 사용량 기록으로 전후를 비교한다([SRE 기록](docs/SRE.md)).
- `ss-agy-usage`가 계정별 사용량을 읽지만, 이 저장소에는 계정 식별자·이메일·토큰·실제 잔여량을 저장하지 않는다.
- 화면 실행은 Chrome/CDP와 `ss-*` 도구만 사용한다.

## 전체 AI 직원

AI 직원 20명을 네 영역으로 나눈다. 공개 문서에는 **이름과 용도만** 적고, 내부 식별자·작업 폴더·채널·계정은 넣지 않는다.

| 영역 | 인원 | 용도 |
|---|---|---|
| **Smartstore** | 17 | 상품 관측·경쟁가 비교·등록·주문 이행·회계·인프라 운영과 지휘본부 점검 |
| **블로그** | 1 | 기술·교육 블로그 글 기획·작성·개편 |
| **보안** | 1 | 서버 정기 보안 점검(일일 판독·주간 검토·월간 위생·웹 노출·분기 훈련)과 용량 점검 — 실행은 사람 승인 뒤 |
| **개인 업무** | 1 | 이력서·채용 공고, 청약 공고, 체험단·설문 등 개인 업무([`docs/TESS.md`](docs/TESS.md)) |

<p align="center">
  <img src="docs/assets/employee-network.svg" alt="AI employee areas" width="100%">
</p>

| 영역 | 팀 | 직원 | 용도 |
|---|---|---|---|
| Smartstore | 지휘본부 | Olivia (COO) | 원본 증거와 장부의 교차 검증 |
| Smartstore | 지휘본부 | Ethan (CTO) | 직원 상태·문서·연결 품질 점검, 개선안 |
| Smartstore | 지휘본부 | Sophia (CFO) | 가격·이벤트·성과 지표 조언 |
| Smartstore | 지휘본부 | Daniel (CSO) | 자금·정책·중장기 전략 조언 |
| Smartstore | 플랫폼팀 | Mia | 상품 등록·재고·상세·장부 상태 업데이트 |
| Smartstore | 영업팀 | Noah | 상품 정보 관측·새 상품 발굴 |
| Smartstore | 영업팀 | Ava | 경쟁가 2차 비교 판정 |
| Smartstore | 퍼블리싱팀 | Grace | 모든 팀 보조 — 상품 트리(본편·에디션·DLC 연결) |
| Smartstore | 인프라팀 | Mason | 승인된 배포·연동·서비스 상태 |
| Smartstore | 인프라팀 | Liam | 백업·복원·보존 상태 |
| Smartstore | 주문이행팀 | Emma | 주문 사건 관제 |
| Smartstore | 주문이행팀 | Lucas | 이행 상태 모니터링 |
| Smartstore | 주문이행팀 | James | 주문 이행 주담당 |
| Smartstore | 주문이행팀 | Leo | 고객 전달 |
| Smartstore | 회계팀 | Nora | 원장·원가·조정 전표 |
| Smartstore | 회계팀 | Henry | 정산·세금계산서·입금 대조 |
| Smartstore | 경리팀 | Ella | 원본 분류와 승인 자료 준비 |
| 블로그 | 블로그팀 | Chloe | 기술·교육 블로그 운영 |
| 보안 | 보안·인프라 | Alex | 정기 보안 점검·용량 점검(승인 뒤 실행) |
| 개인 업무 | — | Tess | 이력서·청약·체험단·설문 |

### 직원 문서 계약

- `IDENTITY.md`: 표시명과 역할 식별
- `SOUL.md`: 판단 원칙과 금지 범위
- `AGENTS.md`: 실행 주기, 인계선, 승인, 중단 조건
- `TOOLS.md`: 허용 도구와 데이터 범위
- `USER.md`: 사용자 응답 형식과 보고 기준

지휘본부는 직접 실무를 실행하지 않고 검증·조언·인계를 담당한다. 이행·결제·고객정보·민감한
업무 데이터는 역할 문서만으로 권한이 생기지 않으며, 연결된 업무 도구와 별도 승인 경계를 거쳐야 한다.

## Slack 연동 모델

### 사원 스킬

운영 서버에서 각 사원에 연결된 스킬을 공개용으로 정리해 사원별로 둔다(공개 동기화 도구가 매번 다시 만든다).
외부 사이트 이름·서버 경로·계정·포트·비밀값 위치는 바꾸거나 지우고, 경로는 저장소 기준 상대 경로로 적는다.
외부 사이트별 조회·주문 이행·경쟁 비교·가격 정책(영업비밀), 회계 실무·판매 채널 설정(거래·계정 자료), 서버 런북·네트워크·권한·노출 점검(보안) 스킬은
절차 대신 **공개 요약**(목적·입출력·경계)만 둔다. 본문을 공개하는 스킬도 금액은 `<금액>`, 판매처 이름은 `<판매처>`로 바꾼다.

| 팀 | 사원 | 스킬 목록 | 본문 공개 | 공개 요약 |
|---|---|---|---|---|
| 지휘본부 | Olivia | [`profiles/ss-coo/skills`](profiles/ss-coo/skills/README.md) | 17 | 4 |
| 지휘본부 | Ethan | [`profiles/ss-cto/skills`](profiles/ss-cto/skills/README.md) | 15 | 1 |
| 지휘본부 | Sophia | [`profiles/ss-cfo/skills`](profiles/ss-cfo/skills/README.md) | 21 | 2 |
| 지휘본부 | Daniel | [`profiles/ss-cso/skills`](profiles/ss-cso/skills/README.md) | 15 | 0 |
| 플랫폼팀 | Mia | [`profiles/ss-platform/skills`](profiles/ss-platform/skills/README.md) | 6 | 4 |
| 영업팀 | Noah | [`profiles/ss-sales-catalog/skills`](profiles/ss-sales-catalog/skills/README.md) | 4 | 3 |
| 영업팀 | Ava | [`profiles/ss-sales-market/skills`](profiles/ss-sales-market/skills/README.md) | 1 | 3 |
| 주문이행팀 | Emma | [`profiles/ss-order-watch/skills`](profiles/ss-order-watch/skills/README.md) | 1 | 0 |
| 주문이행팀 | Lucas | [`profiles/ss-fulfill-monitor/skills`](profiles/ss-fulfill-monitor/skills/README.md) | 0 | 2 |
| 주문이행팀 | James | [`profiles/ss-fulfill-main/skills`](profiles/ss-fulfill-main/skills/README.md) | 0 | 5 |
| 주문이행팀 | Leo | [`profiles/ss-delivery/skills`](profiles/ss-delivery/skills/README.md) | 0 | 1 |
| 회계팀 | Henry | [`profiles/ss-accounting-naver/skills`](profiles/ss-accounting-naver/skills/README.md) | 4 | 3 |
| 회계팀 | Nora | [`profiles/ss-accounting-web/skills`](profiles/ss-accounting-web/skills/README.md) | 3 | 4 |
| 경리팀 | Ella | [`profiles/ss-bookkeeping/skills`](profiles/ss-bookkeeping/skills/README.md) | 0 | 2 |
| 인프라팀 | Mason | [`profiles/ss-infra-ops/skills`](profiles/ss-infra-ops/skills/README.md) | 6 | 1 |
| 인프라팀 | Liam | [`profiles/ss-infra-data/skills`](profiles/ss-infra-data/skills/README.md) | 9 | 6 |
| 퍼블리싱팀 | Grace | [`profiles/ss-publishing/skills`](profiles/ss-publishing/skills/README.md) | 2 | 0 |

17명은 하나의 공용 앱이 아니라 직원별 Slack App Manifest를 사용한다. 각 매니페스트는 다음 계약을 가진다.

- Slack Socket Mode 기반 연결
- 직원별 앱 표시명·봇 표시명·프로필 ID
- 역할별 담당 채널과 DM 흐름
- Hermes gateway 명령 endpoint
- 토큰·사용자 ID는 저장소에 기록하지 않음

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>17 Apps</strong><br><sub>직원별 표시명·봇·권한</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>Socket Mode</strong><br><sub>실시간 이벤트 전달</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>Hermes Gateway</strong><br><sub>프로필·작업공간 연결</sub></td>
      <td align="center">→</td>
      <td align="center"><strong>Approval Gate</strong><br><sub>예외·확정·중단</sub></td>
    </tr>
  </table>
</div>

```text
Slack App Olivia (ss-최고운영)
        |
        v
Hermes profile ss-coo
        |
        v
workspace-ss-coo
```

매니페스트는 `slack_apps/ss-*/app-manifest.yaml`에, 17개 앱의 비밀값 없는 매핑은
`slack_apps/employee-integrations.yaml`에 저장한다. 실제 토큰 발급과 환경변수 등록은 운영 서버의
비공개 설정에서 수행한다.

## 저장소 파일 트리

<details>
<summary><strong>공개 저장소 구조 펼쳐보기</strong></summary>

```text
workspace-agent/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   ├── assets/
│   │   ├── ai-staff-model.png   # AI 사원·모델 화면(계정·사용량 가림)
│   │   ├── soc-dashboard.png    # 통합 보안 대시보드 요약(수치 가림)
│   │   ├── employee-network.svg
│   │   ├── n8n/                  # 워크플로 구성도(ss-n8n-snapshot 자동 생성, 다크 테마)
│   │   └── workspace-agent-hero.svg
│   ├── SRE.md                # 코드 + AI 운영 최적화 기록(속도·토큰·효율·품질 전후 수치)
│   ├── FLOWMAP.md            # 작업 흐름 지도 공개 요약(허용 목록 단계만, 그림 3장)
│   ├── N8N.md                # n8n 워크플로 구성도(그림 모음)
│   ├── TESS.md               # Tess(개인 업무 AI) 업무·구조
│   ├── HISTORY.md            # 변경·철수 이력(README는 현재 상태만)
│   ├── history/              # 이전 문서 보관
│   └── operations/
│       ├── employee-skill-catalog.md     # 사원별 모델·스킬 이름 카탈로그
│       ├── accounting-reconciliation.md  # 회계 요약·자료 상태·원가 대조 계약
│       ├── ledger-quality.md             # 상품 변동·오탐 품질 계약
│       └── order-fulfillment-mail.md        # 주문·이행·메일 공개 운영 계약
├── frontend/
│   ├── src/                  # React 화면·상대 경로 API 계약·스타일
│   │   ├── Dashboard.tsx     # 비민감 통합 관제 화면
│   │   ├── Orders.tsx        # 가림 값 기반 주문 현황 화면
│   │   ├── Changes.tsx       # 상품 변동 읽기 전용 화면
│   │   ├── Audits.tsx        # 오탐 내역 읽기 전용 화면
│   │   ├── AcctSummary.tsx   # 기간별 회계 요약 화면
│   │   └── Mail.tsx          # 가림 값 기반 메일 전달 상태 화면
│   ├── package.json
│   └── README.md
├── infra/
│   ├── README.md             # 공개 코드 범위(무엇을 넣고 무엇을 뺐나)
│   ├── runner/tick.py        # 상주 실행기: Django 한 번 준비 → 회차마다 fork, 코드 바뀌면 스스로 재시작
│   ├── ledger/latest.py      # 상품별 최신 기록만 묶음 질의(전체 기록 로드 없이)
│   ├── ledger/apps.py        # JSON 필드 읽기를 orjson으로(결과 동일한 경우만)
│   └── alerts/
│       ├── bin/              # 사건 기록기와 자동화 웹훅 전송기
│       ├── producers/        # 런타임·프록시·heartbeat·배치 알림 지점
│       ├── systemd/          # 1분 주기 전송 서비스·타이머
│       └── README.md         # 공개 알림 계약과 운영 비공개 경계
├── slack_apps/
│   ├── employee-integrations.yaml
│   ├── ss-accounting-naver/app-manifest.yaml
│   ├── ss-accounting-web/app-manifest.yaml
│   ├── ss-bookkeeping/app-manifest.yaml
│   ├── ss-cfo/app-manifest.yaml
│   ├── ss-coo/app-manifest.yaml
│   ├── ss-cso/app-manifest.yaml
│   ├── ss-cto/app-manifest.yaml
│   ├── ss-delivery/app-manifest.yaml
│   ├── ss-infra-data/app-manifest.yaml
│   ├── ss-infra-ops/app-manifest.yaml
│   ├── ss-order-watch/app-manifest.yaml
│   ├── ss-platform/app-manifest.yaml
│   ├── ss-publishing/app-manifest.yaml
│   ├── ss-fulfill-main/app-manifest.yaml
│   ├── ss-fulfill-monitor/app-manifest.yaml
│   ├── ss-sales-market/app-manifest.yaml
│   └── ss-sales-catalog/app-manifest.yaml
├── profiles/
│   ├── ss-accounting-naver/profile.yaml
│   ├── ss-accounting-web/profile.yaml
│   ├── ss-bookkeeping/profile.yaml
│   ├── ss-cfo/profile.yaml
│   ├── ss-coo/profile.yaml
│   ├── ss-cso/profile.yaml
│   ├── ss-cto/profile.yaml
│   ├── ss-delivery/profile.yaml
│   ├── ss-infra-data/profile.yaml
│   ├── ss-infra-ops/profile.yaml
│   ├── ss-order-watch/profile.yaml
│   ├── ss-platform/profile.yaml
│   ├── ss-publishing/profile.yaml
│   ├── ss-fulfill-main/profile.yaml
│   ├── ss-fulfill-monitor/profile.yaml
│   ├── ss-sales-market/profile.yaml
│   ├── ss-sales-catalog/profile.yaml
│   ├── <사원>/skills/        # 사원별 스킬(README.md 목록 + 스킬별 SKILL.md·sections·references)
│   └── _shared/skills/       # 여러 사원이 함께 쓰는 스킬
├── workspace-blog/
│   ├── AGENTS.md
│   ├── IDENTITY.md
│   ├── SOUL.md
│   ├── TOOLS.md
│   └── USER.md
├── workspace-infra/
│   ├── AGENTS.md
│   ├── IDENTITY.md
│   ├── SOUL.md
│   ├── TOOLS.md
│   └── USER.md
├── workspace-ss-accounting-naver/
│   ├── AGENTS.md
│   ├── IDENTITY.md
│   ├── SOUL.md
│   ├── TOOLS.md
│   └── USER.md
├── workspace-ss-accounting-web/
├── workspace-ss-bookkeeping/
├── workspace-ss-cfo/
├── workspace-ss-coo/
├── workspace-ss-cso/
├── workspace-ss-cto/
├── workspace-ss-delivery/
├── workspace-ss-infra-data/
├── workspace-ss-infra-ops/
├── workspace-ss-order-watch/
├── workspace-ss-platform/
├── workspace-ss-publishing/
│   └── skills/.gitkeep
├── workspace-ss-fulfill-main/
│   └── skills/.gitkeep
├── workspace-ss-fulfill-monitor/
│   └── skills/.gitkeep
├── workspace-ss-sales-market/
└── workspace-ss-sales-catalog/
```

</details>

각 Smartstore workspace의 표준 문서는 동일한 계약을 따른다. 스킬 본문은 `profiles/<사원>/skills/`에 있고,
workspace의 `skills/`는 운영 구조를 맞추기 위한 빈 폴더 표식만 저장한다. Git은 빈 폴더를 추적할 수 없으므로 `.gitkeep`을 사용한다.

## 기술적 포인트

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>Stateful</strong><br><sub>재시작·중복·부분 실패 복구</sub></td>
      <td align="center"><strong>Role-based</strong><br><sub>17개 역할과 명시적 권한 경계</sub></td>
      <td align="center"><strong>Replaceable</strong><br><sub>브라우저 실행기 교체 가능</sub></td>
      <td align="center"><strong>Auditable</strong><br><sub>상태 전이·outbox·감사 이력</sub></td>
    </tr>
  </table>
</div>

### 상태 중심 설계

스케줄러나 AI 대화가 중단되어도 마지막 성공 조회 지점, 외부 식별자, 작업 임대, 상태 전이를
DB에서 복구할 수 있다. 이는 단순 자동화 스크립트와 달리 재시작·중복·부분 실패를 설계 대상으로 삼은 부분이다.

### 권한 중심 AI 조직

17명의 AI 직원을 하나의 범용 에이전트로 만들지 않고 역할별 프로필·작업공간·문서·도구 범위로 분리했다.
문서 계약은 사람 조직의 직무기술서와 비슷한 역할을 하며, 실행 권한은 DB와 업무 API가 추가로 제한한다.

### 브라우저 자동화의 교체 가능성

주 브라우저 worker와 보조 엔진을 업무 코어에서 분리해 화면 변경이나 자동화 엔진 교체가
상태 모델·감사 이력·직원 역할을 다시 설계하는 일로 번지지 않도록 했다.

### 문서와 실행 설정의 분리

공개 저장소에는 재현 가능한 구조와 비민감 계약만 두고, 운영 서버에는 비공개 환경변수,
브라우저 세션, 인증 설정, 업무 스킬 본문을 둔다. 공개 가능한 설계와 운영 비밀을 분리하는
저장소 경계를 명확히 한 것이 이 프로젝트의 중요한 운영 설계다.

## AI 보안

서버 보안은 보안 AI 직원 Alex가 맡는다. 탐지·수집은 오픈소스 도구와 코드가 하고, Alex는 결과를 읽어 의미와 사용자 할 일을
보고한다. 차단·정리처럼 되돌리기 어려운 조치는 사람 승인 뒤에만 실행한다. 아래는 업무 웹의 통합 보안 대시보드(SOC) 요약 화면이며 수치는 가렸다.

<p align="center">
  <img src="docs/assets/soc-dashboard.png" alt="통합 보안 대시보드(SOC) 요약 화면" width="100%">
</p>

| 계층 | 도구 | 하는 일 |
|:---|:---|:---|
| 네트워크 | Suricata | 네트워크 침입 탐지(IDS) |
| 호스트 | auditd · osquery | 커널 감사 기록, 호스트 상태 정기 질의 |
| 파일·로그 | YARA · Sigma | 악성 파일 패턴 검사, 로그 탐지 규칙 평가 |
| 차단 | fail2ban · nftables | 반복 공격 차단, 공개 차단 목록, 지역 접근 제한 |
| AI 판독 | Alex | 일일·주간·월간·분기 점검 결과를 요약해 보고 |

탐지 규칙·차단 목록·점검 항목의 세부와 현재 발견 목록은 공개하지 않는다.

### 도입 배경

2026-10-27, 서버 CPU 부하가 평소의 약 4배로 오른 것을 계기로 침해를 확인했다.

| 구분 | 내용 |
|:---|:---|
| **침투 경로** | 인터넷에 공개된 Git 호스팅 서비스 **Gitea**(회원가입 개방). 저장소 쓰기 권한으로 서버 쪽 Git 훅을 심는 취약점 **CVE⁠-⁠2026⁠-⁠60004**로 침투한 것으로 강하게 추정(포렌식 확정은 불가) |
| **악성 채굴** | Gitea 실행 계정으로 **Monero 채굴기**가 정상 프로세스 이름으로 위장해 상주(8월 말~9월부터). 감시 프로세스·예약 작업으로 재실행, 원격제어 에이전트도 함께 설치 |
| **omniroute** | AI 모델 중계 서비스 **omniroute**의 원격 명령 실행 취약점 **CVE⁠-⁠2026⁠-⁠88062**(CVSS 9.5)를 노린 요청이 실제로 52건 관측됐다 — 로그인 요구 설정 덕분에 전부 거부. 자격 증명 노출 취약점 **CVE⁠-⁠2026⁠-⁠116634**는 버전 범위에 들었으나 조건(로그인 꺼짐)에 해당하지 않았다 |
| **봉쇄** | Gitea와 실행 계정 제거, 악성 통신 차단, 불필요한 서비스·포트 정리, 클라우드 메타데이터 v1 비활성화, omniroute 철수, 커널·패키지 업데이트 |
| **결과** | 탐지 계층(Suricata·auditd·osquery·YARA·Sigma·fail2ban)과 AI 직원 Alex의 정기 판독을 도입 — 탐지 규칙은 이 사고의 실제 증거로 양성·음성 시험을 거친다 |

## 공개 범위와 보안 정책

<div align="center">
  <table>
    <tr>
      <td align="center"><strong>공개</strong><br><sub>역할 문서 · 구조 · 계약 · 구성도<br>재현 가능한 공개 레이어</sub></td>
      <td align="center"><strong>비공개</strong><br><sub>인증정보 · 거래 데이터 · 세션<br>운영 런타임 · 주문 이행 자료</sub></td>
    </tr>
  </table>
</div>

저장소에 포함하지 않는 항목:

<table>
  <tr>
    <td>API key, access token, OAuth token, 비밀번호, private key</td>
    <td>Slack Bot/App Token과 사용자 ID</td>
  </tr>
  <tr>
    <td>브라우저 쿠키·세션·인증 파일</td>
    <td>PostgreSQL·SQLite·n8n 실행 데이터</td>
  </tr>
  <tr>
    <td>고객 이메일, 결제정보, 상품 전달 정보, 원본 장부</td>
    <td>외부 판매 채널별 계정·가격·주문 자료와 주문 이행 playbook</td>
  </tr>
  <tr>
    <td>주문 이행·외부 사이트별 조회·경쟁 비교·회계 실무·서버 보안 스킬의 절차 본문(공개 요약만 둔다)</td>
    <td>로그, 캐시, 런타임 상태, 내부 비밀 설정</td>
  </tr>
</table>

`.gitignore`는 주문이행팀 스킬과 외부 판매 채널별 자료가 실수로 추가되지 않도록 경로명 기반 차단 규칙도 포함한다.
공개 저장소에 올리는 파일은 문서 allowlist와 staged diff 검사를 거친다.

## 검증 명령

<div align="center">
  <img src="https://img.shields.io/badge/Formatting-git%20diff%20--check-16A34A?style=flat-square" alt="Formatting check" />
  <img src="https://img.shields.io/badge/Secrets-Excluded-16A34A?style=flat-square" alt="Secrets excluded" />
  <img src="https://img.shields.io/badge/Skills-Public%20Sanitized-6C5CE7?style=flat-square" alt="Sanitized public skills" />
</div>

<details>
<summary><strong>공개 저장소 검증 명령 펼쳐보기</strong></summary>

```bash
git diff --check
git ls-files '*SKILL.md'
git ls-files '*skills/*'
git ls-files | grep -Ei 'credentials|secrets|token|private' || true
find . -type f \( -name '.env' -o -name '*.sqlite3' -o -name '*.lock' \) -print
```

</details>

앞의 두 `SKILL.md` 목록은 정리된 공개 스킬이다. 정상 공개 상태에서는 인증파일, 데이터베이스, 외부 판매 채널별 파일이 출력되지 않아야 한다.

## 현재 상태

- AI 직원 17명(8개 팀)의 프로필·작업공간·역할 문서와 사원별 스킬을 공개 범위로 정리해 둔다.
- Claw3D 직원 레지스트리와 Hermes 작업공간, 직원별 Slack App·Socket Mode 연동 계약을 갖췄다.
- 상품 장부·회계 장부·계산기·정책·보낸 메일·주문 현황·AI 사원·작업 로직 화면의 공개 프런트엔드 계약을 둔다.
- **AI는 판단, 금액 계산은 코드**: AI 직원은 순이익·환산을 직접 계산하지 않고 공통 계산 도구 결과만 쓴다. 판정 작업에서 AI는 판정만 답하고 기록은 코드가 계산해 쓴다.
- AI 직원의 '완료' 보고는 코드가 근거(작업 시각·관측·변경 기록)로 확인한 뒤에만 다음 단계로 넘긴다.
- 회귀 시험 1,480여 개를 통과해야만 업무 웹을 배포한다. 알림 문구 원본과 운영 워크플로가 같은지도 배포 전에 검사한다.
- 서버 혼잡·사용량 한도·계정 차단을 구분한 단계별 모델 전환, 이행 작업 무중단 재시도와 감시 재투입.
- 같은 후보는 지난 판정을 다시 쓰고 뻔한 '다른 상품'은 코드가 판정한다. 일부는 표본으로 뽑아 AI에게 따로 물어 어긋남을 감시한다.
- 새 상품 등록은 후보를 묶어 실행한다. AI는 제목과 소개 글만 쓰고 등록 절차와 등록 뒤 확인은 코드가 한다.
- 관측 주기는 상품마다 변화가 잦으면 짧게, 드물면 길게 자동으로 조절한다.
- 가격 변동은 다시 검증한 뒤 자동으로 반영하고, 반영한 뒤 한 번 더 확인한다.
- 매일 직원 20명의 실제 응답을 점검하고, 코드가 바뀐 상주 작업은 스스로 다시 시작한다.
- 보안 갱신은 백업을 확인하고 사본에서 시험한 뒤 자동으로 적용한다. 서버 재부팅은 사람만 실행한다.
- 외부 사이트 보안확인은 1차 Byparr → 2차 Patchright → 3차 Gemini(agy 브라우저) → 4차 코드 체크박스로 자동 처리하고, 실패·중단만 알린다.
- 오탐은 코드가 자동으로 2차 확인하고, 신고는 유형별 담당 AI 직원에게 배정한다(경쟁가 → 시장 비교, 상품 정보 → 재관측 뒤 비교, 등록 내용 → 플랫폼, 계산·규칙 → 코드 근거 제시).
- 문제를 고칠 때마다 같은 문제의 재발을 알리는 감시 항목을 함께 추가한다.
- 운영 정본·결정 기록은 비공개 git으로 버전 관리한다.
- 공개 저장소 갱신은 금지어 검사(외부 사이트·판매처·계정·채널 ID·주소·비밀값·서버 경로)를 통과해야만 올린다. 경로는 저장소 기준 상대 경로로 쓴다.
- 주문 이행·외부 사이트별 조회·경쟁 비교·가격 정책·회계 실무·서버 보안 스킬은 절차를 공개하지 않고 공개 요약만 둔다.

변경·철수 이력은 [`docs/HISTORY.md`](docs/HISTORY.md)에 따로 정리한다.

## 라이선스

이 저장소의 원본 문서, 구성 파일, SVG 시각화 자산은 [Apache License 2.0](LICENSE)으로 공개한다.
외부 서비스·상표·라이브러리·의존성은 각 권리자의 라이선스와 이용약관을 따르며, 이 저장소의 라이선스가
그 권리를 대신 부여하지 않는다. 비공개 운영 데이터와 서버 로컬 스킬은 이 저장소의 배포 대상이 아니다.
