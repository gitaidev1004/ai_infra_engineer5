# GitOps 기반 AI 인프라 설계 및 통합 프로젝트 (VOL.5) — 실습 소스코드

이 압축 파일은 교재에 수록된 소스코드를 교재와 동일한 경로로 담고 있습니다.

## 실행 환경

- 운영체제: 윈도우 10 / 윈도우 11
- 편집기: Visual Studio Code
- 파이썬: 3.13.x

## 사용 방법

1. 압축을 풀어 원하는 폴더(예: `D:\ai_infra`)에 둡니다.
2. VS Code에서 `파일 > 폴더 열기`로 그 폴더를 엽니다.
3. 교재에 적힌 터미널 명령을 그대로 입력해 실행합니다.

## 수록 파일 목록

| 경로 | 줄 수 |
|---|---|
| `ch01/ai-api-service/app/config.py` | 32 |
| `ch01/ai-api-service/.gitignore` | 21 |
| `ch01/ai-api-service/requirements.txt` | 9 |
| `ch01/ai-api-service/app/service.py` | 52 |
| `ch01/ai-api-service/pyproject.toml` | 18 |
| `ch01/ai-api-service/tests/test_service.py` | 51 |
| `ch01/ai-api-service/tests/test_config.py` | 21 |
| `ch01/ai-api-service/Dockerfile` | 30 |
| `ch01/ai-api-service/.dockerignore` | 20 |
| `ch01/ai-api-service/.github/workflows/hello.yml` | 19 |
| `ch01/ai-api-service/app/main.py` | 36 |
| `ch01/ai-api-service/.github/workflows/ci.yml` | 82 |
| `ch01/ai-api-service/k8s/deployment.yaml` | 53 |
| `ch01/ai-api-service/k8s/service.yaml` | 14 |
| `ch01/ai-api-service/.github/workflows/cd.yml` | 63 |
| `ch01/ai-api-service/scripts/verify_deploy.py` | 58 |
| `ch02/01_strategy/recreate.yaml` | 24 |
| `ch02/01_strategy/watch_downtime.py` | 33 |
| `ch02/01_strategy/rolling.yaml` | 16 |
| `ch02/01_strategy/bluegreen-blue.yaml` | 16 |
| `ch02/01_strategy/bluegreen-svc.yaml` | 17 |
| `ch02/01_strategy/canary.yaml` | 26 |
| `ch02/02_zero_downtime/app.py` | 95 |
| `ch02/02_zero_downtime/Dockerfile` | 13 |
| `ch02/02_zero_downtime/probes.yaml` | 44 |
| `ch02/02_zero_downtime/graceful-part.yaml` | 14 |
| `ch02/02_zero_downtime/pdb.yaml` | 8 |
| `ch02/03_verify/verify_deploy.py` | 97 |
| `ch02/04_rollback/history-limit.yaml` | 12 |
| `ch02/04_rollback/rollback.py` | 76 |
| `ch02/04_rollback/migrate-job.yaml` | 21 |
| `ch02/05_model/version-env.yaml` | 30 |
| `ch02/05_model/init-download.yaml` | 40 |
| `ch02/05_model/ab_compare.py` | 58 |
| `ch02/05_model/model_smoke.py` | 57 |
| `ch03/01_base/deployment.yaml` | 40 |
| `ch03/01_base/service.yaml` | 13 |
| `ch03/01_base/configmap.yaml` | 9 |
| `ch03/02_repo/구조.txt` | 9 |
| `ch03/03_kustomize/base/kustomization.yaml` | 15 |
| `ch03/03_kustomize/overlays/dev/patch-replicas.yaml` | 7 |
| `ch03/03_kustomize/overlays/dev/kustomization.yaml` | 22 |
| `ch03/03_kustomize/overlays/prod/patch-resources.yaml` | 18 |
| `ch03/04_helm/ai-api-chart/Chart.yaml` | 10 |
| `ch03/04_helm/ai-api-chart/values.yaml` | 23 |
| `ch03/04_helm/ai-api-chart/templates/_helpers.tpl` | 10 |
| `ch03/04_helm/ai-api-chart/templates/deployment.yaml` | 31 |
| `ch03/04_helm/ai-api-chart/values-prod.yaml` | 16 |
| `ch03/05_argocd/app-dev.yaml` | 26 |
| `ch03/05_argocd/app-dev-helm.yaml` | 23 |
| `ch03/07_ai/base/deployment.yaml` | 70 |
| `ch03/07_ai/base/configmap.yaml` | 13 |
| `ch03/08_helm_ai/ai-api-chart/templates/deployment-part.yaml` | 33 |
| `ch03/08_helm_ai/ai-api-chart/values-prod.yaml` | 21 |
| `ch03/08_helm_ai/argocd/app-prod-helm.yaml` | 26 |
| `ch03/09_strategy/appset-envs.yaml` | 30 |
| `ch03/09_strategy/rbac-cm.yaml` | 19 |
| `ch03/10_sync/update-image-tag.yml` | 29 |
| `ch04/01_basics/check_privilege.py` | 46 |
| `ch04/01_basics/threat_model.yaml` | 41 |
| `ch04/02_container/app/main.py` | 22 |
| `ch04/02_container/Dockerfile.basic` | 8 |
| `ch04/02_container/Dockerfile` | 32 |
| `ch04/02_container/scan_summary.py` | 48 |
| `ch04/03_k8s/01-rbac.yaml` | 31 |
| `ch04/03_k8s/02-serviceaccount.yaml` | 16 |
| `ch04/03_k8s/03-deployment.yaml` | 34 |
| `ch04/03_k8s/04-networkpolicy.yaml` | 51 |
| `ch04/03_k8s/05-namespace-pss.yaml` | 19 |
| `ch04/04_api/jwt_tool.py` | 80 |
| `ch04/04_api/ingress-tls.yaml` | 29 |
| `ch04/04_api/rate_limit.py` | 62 |
| `ch04/04_api/main.py` | 68 |
| `ch04/05_ops/secret.yaml` | 31 |
| `ch04/05_ops/deployment-secret.yaml` | 23 |
| `ch04/05_ops/audit-policy.yaml` | 24 |
| `ch04/05_ops/security_check.py` | 123 |
| `ch05/01_cloud/check_cidr.py` | 33 |
| `ch05/02_sizing/sizing.py` | 67 |
| `ch05/02_sizing/storage_net.py` | 53 |
| `ch05/02_sizing/cost.py` | 72 |
| `ch05/03_ops/backup_job.py` | 71 |
| `ch05/05_docs/make_ops_docs.py` | 104 |
| `ch06/01_design/service_spec.yaml` | 19 |
| `ch06/02_deploy/app/Dockerfile` | 25 |
| `ch06/02_deploy/k8s/01-app.yaml` | 56 |
| `ch06/02_deploy/k8s/03-servicemonitor.yaml` | 15 |
| `ch06/03_perf/app/app.py` | 42 |
| `ch06/03_perf/k8s/10-vision.yaml` | 48 |
| `ch06/03_perf/load/locustfile.py` | 36 |
| `ch06/03_perf/k8s/12-alert-rules.yaml` | 33 |
| `ch06/04_aiops/config/scenarios.yaml` | 39 |
| `ch06/04_aiops/ops/detector.py` | 45 |
| `ch06/04_aiops/ops/aiops_main.py` | 75 |
| `ch06/04_aiops/k8s/20-rbac.yaml` | 27 |
| `ch06/04_aiops/ops/recovery.py` | 65 |
| `ch06/04_aiops/ops/history.py` | 63 |
| `ch06/05_integration/.github/workflows/ci.yml` | 66 |
| `ch06/05_integration/argocd/application.yaml` | 28 |
| `ch06/05_integration/k8s/base/20-services.yaml` | 18 |
| `ch06/05_integration/ops/switch.py` | 77 |
