# AI 사원·스킬 공개 카탈로그

2026-12-04 운영 서버 기준(사원 프로필의 실제 연결 스킬) 역할, 팀, 모델 라벨과 연결 스킬 이름만
기록한다. 공통 실행 틀 스킬(autonomous-ai-agents)은 모든 사원에 있어 생략한다. 이 문서는 공개 카탈로그이며 스킬 본문, 실행 명령, 계정, 작업공간, 파일 경로,
사용량 원문, 고객·주문·금융 자료는 포함하지 않는다.

`↗` 표시는 공용 또는 공유 계약을 참조하는 스킬이라는 뜻이다. 실제 연결 여부와
실행 상태는 운영 서버의 비공개 설정에서 관리한다.

| 사원 | 프로필 | 팀 | 모델 라벨 | 연결 스킬 |
|---|---|---|---|---|
| Olivia | `ss-coo` | 지휘본부 | GitHub Copilot · GPT-6 Luna | `competitor-price-audit`, `legacy-ledger-reconcile`, `catalog-discovery-v1`, `margin-calc-v1`, `naver-price-compare`, `observe-offer-v1`, `ss-audit-record`, `ss-business-api`, `ss-business-context`, `ss-core-policy`, `ss-data-protection`, `ss-escalation`, `ss-handoff-protocol`, `ss-incident-retry`, `ss-schedule-discipline`, `ss-slack-report`, `ss-untrusted-input`, `ss-work-handoff`, `steam-list-price`, `verify-evidence-crosscheck`, 외부 사이트별 조회 스킬 4개(비공개) |
| Ethan | `ss-cto` | 지휘본부 | GitHub Copilot · GPT-6 Luna | `cto-change-control`, `cto-tech-map`, `review-agent-health`, `sre-improvement`, `ss-audit-record`, `ss-business-api`, `ss-business-context`, `ss-core-policy`, `ss-data-protection`, `ss-escalation`, `ss-handoff-protocol`, `ss-incident-retry`, `ss-schedule-discipline`, `ss-slack-report`, `ss-untrusted-input`, `ss-work-handoff` |
| Sophia | `ss-cfo` | 지휘본부 | GitHub Copilot · GPT-6 Luna | `cfo-finance-command`, `cfo-profit-strategy`, `commerce-margin-audit`, `commerce-margin-calculator`, `competitor-news-monitor`, `finance-tax-helper`, `finance-variance-analysis`, `margin-calc-v1`, `product-portfolio-strategy`, `product-price-monitor`, `smartstore-cfo-advisor`, `ss-audit-record`, `ss-business-api`, `ss-business-context`, `ss-core-policy`, `ss-data-protection`, `ss-escalation`, `ss-handoff-protocol`, `ss-incident-retry`, `ss-schedule-discipline`, `ss-slack-report`, `ss-untrusted-input`, `ss-work-handoff` |
| Daniel | `ss-cso` | 지휘본부 | GitHub Copilot · GPT-6 Luna | `government-support-survey`, `policy-loan-survey`, `product-portfolio-strategy`, `ss-audit-record`, `ss-business-api`, `ss-business-context`, `ss-core-policy`, `ss-data-protection`, `ss-escalation`, `ss-handoff-protocol`, `ss-incident-retry`, `ss-schedule-discipline`, `ss-slack-report`, `ss-untrusted-input`, `ss-work-handoff` |
| Mia | `ss-platform` | 플랫폼팀 | Gemini 4 Hydrogen (High) | `ledger-store-cycle`, `margin-calc-v1`, `seo-cycle`, `smartstore-brand-assets`, `smartstore-cs-records`, `smartstore-product-listing`, `smartstore-seller-center`, `smartstore-stock-safety`, `ss-browser-lease`, `store-rebuild-migration` |
| Noah | `ss-sales-catalog` | 영업팀 | Gemini 4 Hydrogen (High) | `legacy-ledger-reconcile`, `catalog-discovery-v1`, `margin-calc-v1`, `observe-offer-v1`, `ss-browser-lease`, `steam-list-price`, 외부 사이트별 조회 스킬 4개(비공개) |
| Ava | `ss-sales-market` | 영업팀 | Gemini 4 Hydrogen (High) | `margin-calc-v1`, `naver-price-compare`, `observe-offer-v1`, `ss-browser-lease` |
| Emma | `ss-order-watch` | 주문이행팀 | Gemini 4 Hydrogen (High) | `order-event-triage` |
| Lucas | `ss-fulfill-monitor` | 주문이행팀 | Gemini 4 Hydrogen (High) | `account-health-v1`, `ss-browser-lease` |
| James | `ss-fulfill-main` | 주문이행팀 | Gemini 4 Hydrogen (High) | `margin-calc-v1`, `fulfillment-handoff`(비공개), `fulfillment-order-v1`(비공개), `ss-browser-lease`, `fulfillment-v1`(비공개) |
| Leo | `ss-delivery` | 주문이행팀 | Gemini 4 Hydrogen (High) | `key-delivery-v1` |
| Henry | `ss-accounting-naver` | 회계팀 | Gemini 4 Hydrogen (High) | `accounting-web-v1`, `ledger-core`, `naver-sales-settlement`, `cost-sales-reconcile`, `refund-adjustment`, `tax-invoice-monthly`, `vat-return-yearly` |
| Nora | `ss-accounting-web` | 회계팀 | Gemini 4 Hydrogen (High) | `accounting-documents`, `accounting-web-v1`, `card-expense-import`, `deposit-match`, `ledger-core`, `month-close`, `refund-adjustment` |
| Ella | `ss-bookkeeping` | 경리팀 | Gemini 4 Hydrogen (High) | `accounting-web-v1`, `jangbu-standardize` |
| Mason | `ss-infra-ops` | 인프라팀 | Gemini 4 Hydrogen (High) | `alert-triage`, `smartstore-infra-runbook`, `ss-approved-deploy`, `ss-backup-restore-check`, `ss-git-manage`, `ss-retention-purge`, `ss-service-health` |
| Liam | `ss-infra-data` | 인프라팀 | Gemini 4 Hydrogen (High) | `dr-terraform`, `infra`, `internal-cloud-storage`, `internal-disk-optimizer`, `internal-network-firewall`, `internal-package-manager`, `internal-rsync`, `oci-blockstorage`, `oci-compute`, `oci-iam`, `oci-network`, `oci-os-monitoring`, `oci-overview`, `oci-safeops`, `ss-backup-restore-check` |
| Grace | `ss-publishing` | 퍼블리싱팀 | Gemini 4 Hydrogen (High) | `all-team-support`, `ledger-product-tree` |

## 공개 경계

- 공개 저장소에는 역할·팀·모델 라벨과 스킬 이름만 둔다.
- 실제 스킬 원문, 브라우저 절차, 채널별 운영 지침, 환경값, 자격증명과 세션은
  운영 서버에만 둔다.
- 이행·발송·가격·상품·원장·백업·복원 작업은 이 카탈로그만으로 실행할 수 없다.
- 스킬 연결 변경은 사용자 승인과 인프라팀의 검증·배포 경계를 따른다.
