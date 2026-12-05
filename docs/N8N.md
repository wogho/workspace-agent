# n8n 워크플로 구성도

운영 중인 n8n 워크플로의 구성도다. `ss-n8n-snapshot --public`이 운영 n8n에서 워크플로를 내보내 노드 이름·종류·연결과
HTTP 대상 종류(업무 API·Slack API)만 남기고, 노드 이름에 공개 낱말 규칙을 적용한 뒤 같은 서버의 미리보기 화면에서 다크 테마로
자동 캡처한다. 코드·URL 경로·헤더·채널 ID·자격증명·실행 데이터는 그림에 들어가지 않는다.

대부분의 예약 흐름은 같은 모양이다: **예약 트리거 → 업무 API에 작업 키 전달 → 결과 확인 → 실패 시 인프라팀 알림 → 알림 전달 확인.**

<table>
  <tr><td colspan="2"><strong>주문·영업</strong></td></tr>
  <tr>
    <td align="center"><strong>주문 조회</strong><br><sub>2분마다 → 주문 관제(Emma)</sub><br><br><img src="assets/n8n/ssOrderPoll0001.png" alt="주문 조회 n8n 흐름" width="100%"></td>
    <td align="center"><strong>네이버 가격 비교</strong><br><sub>2시간마다 → Ava</sub><br><br><img src="assets/n8n/ssSalesMkt001.png" alt="네이버 가격 비교 n8n 흐름" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><strong>새 상품 발굴 연쇄</strong><br><sub>5분마다 확인 → Noah</sub><br><br><img src="assets/n8n/ssSalesDisc001.png" alt="새 상품 발굴 연쇄 n8n 흐름" width="100%"></td>
    <td align="center"><strong>신규 후보 비교</strong><br><sub>발굴 라운드 직후 → Ava</sub><br><br><img src="assets/n8n/ssSalesNew0001.png" alt="신규 후보 비교 n8n 흐름" width="100%"></td>
  </tr>
  <tr><td colspan="2"><strong>플랫폼</strong></td></tr>
  <tr>
    <td align="center"><strong>플랫폼 장부 갱신</strong><br><sub>3시간마다 → Mia</sub><br><br><img src="assets/n8n/ssPlatLedger01.png" alt="플랫폼 장부 갱신 n8n 흐름" width="100%"></td>
    <td align="center"><strong>등록 후보 바로 등록</strong><br><sub>5분마다 확인·순차 → Mia</sub><br><br><img src="assets/n8n/ssPlatRegNow01.png" alt="등록 후보 바로 등록 n8n 흐름" width="100%"></td>
  </tr>
  <tr><td colspan="2"><strong>회계·지휘본부</strong></td></tr>
  <tr>
    <td align="center"><strong>회계팀 정기 업무</strong><br><sub>월초·월 마감·연간 신고 → Henry·Nora</sub><br><br><img src="assets/n8n/ssAcctSchedule1.png" alt="회계팀 정기 업무 n8n 흐름" width="100%"></td>
    <td align="center"><strong>COO 일일 점검</strong><br><sub>매일 17:00 → Olivia</sub><br><br><img src="assets/n8n/ssHqCooDaily001.png" alt="COO 일일 점검 n8n 흐름" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><strong>CTO 일일 점검</strong><br><sub>매일 17:00 → Ethan</sub><br><br><img src="assets/n8n/ssHqCtoDaily001.png" alt="CTO 일일 점검 n8n 흐름" width="100%"></td>
    <td align="center"><strong>CFO 주간 조언</strong><br><sub>월 17:00 → Sophia</sub><br><br><img src="assets/n8n/ssHqCfoWeekly01.png" alt="CFO 주간 조언 n8n 흐름" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><strong>CSO 주간 보고</strong><br><sub>월 17:00 → Daniel</sub><br><br><img src="assets/n8n/ssHqCsoWeekly01.png" alt="CSO 주간 보고 n8n 흐름" width="100%"></td>
    <td></td>
  </tr>
  <tr><td colspan="2"><strong>인프라·알림</strong></td></tr>
  <tr>
    <td align="center"><strong>일일 백업·복원 점검</strong><br><sub>매일 05:00 → Liam</sub><br><br><img src="assets/n8n/ssInfraBackupDaily01.png" alt="일일 백업·복원 점검 n8n 흐름" width="100%"></td>
    <td align="center"><strong>재해 복구 Terraform</strong><br><sub>3일마다 04:00 → Liam</sub><br><br><img src="assets/n8n/ssInfraDr3d0001.png" alt="재해 복구 Terraform n8n 흐름" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><strong>통합 알림 라우팅</strong><br><sub>알림 수신 → 팀별 분기 → 응답 확인</sub><br><br><img src="assets/n8n/ssAlertsToMason1.png" alt="통합 알림 라우팅 n8n 흐름" width="100%"></td>
    <td></td>
  </tr>
</table>
