# CERT r4.2 Research — File Tracker

> 이 문서는 **“이 파일이 무엇이고, 실제로 사용했는가?”**를 추적하기 위한 장부다.  
> 새 `.py`, `.ipynb`, `.json` 또는 주요 결과 파일이 생기면 반드시 이 문서에 추가한다.

## 1. 파일 상태 구분

| 상태 | 의미 |
|---|---|
| 실행 확인 | 실제 실행한 기록 또는 결과가 확인됨 |
| 사용 파일 | 연구에 사용된 파일이지만 실행형 파일이 아님 |
| ⚠️안 | 존재하지만 현재 방법론에서 유효한지 재검토 필요 |
| 행 미확인 | 파일은 있으나 실제 실행 여부를 확인하지 못함 |
| Upstream | 선행연구 원본으로 직접 수정하지 않음 |
| 제외 | 자동생성 또는 Git 관리가 불필요한 파일 |

## 2. 선행연구 및 Feature Extraction

| 단계 | 파일 | 실제 위치 | 출처 | 용도 | 상태 |
|---|---|---|---|---|---|
| Feature Extraction | `feature_extraction.py` | `~/cert/src/lcd-cert/feature_extraction.py` | lcd-dal upstream `3441da7` | CERT r4.2 feature extraction | 🔒 ✅ |
| Temporal Representation | `temporal_data_representation.py` | `~/cert/src/lcd-cert/temporal_data_representation.py` | lcd-dal upstream | 시간 단위 데이터 표현 | 🔒 |
| Example Anomaly Detection | `example_anomaly_detection.py` | `~/cert/src/lcd-cert/example_anomaly_detection.py` | lcd-dal upstream | 선행연구 anomaly detection 예제 | 🔒 |
| Example Classification | `example_classification.py` | `~/cert/src/lcd-cert/example_classification.py` | lcd-dal upstream | 선행연구 classification 예제 | 🔒 |
| Extraction Resume | `resume_extraction.py` | `~/cert/src/lcd-cert/resume_extraction.py` | 로컬 추가 | 기존 Step 1을 재사용하고 Step 2–4 재개 | ✅ |

### `resume_extraction.py`

실제 extraction에 사용한 위치는 변경하지 않는다.

Git repository에는 동일본을 다음 위치에 보관한다.

`scripts/extraction_support/resume_extraction.py`

Upstream repository에서는 untracked 상태이며 선행연구 원본으로 취급하지 않는다.

## 3. 본 연구 코드 및 Notebook

| 단계 | Git 관리 파일 | 기존/실제 위치 | 용도 | 상태 |
|---|---|---|---|---|
| Initial Data Check | `notebooks/01_data_check.ipynb` | `~/cert/notebooks/01_data_check.ipynb` | extraction 결과 초기 확인 | 📄 |
| Data Audit | `scripts/audit/01_data_audit.py` | `/mnt/g/CERT/r4.2/01_data_audit.py` | 행·컬럼·label·불균형·기본 leakage 점검 | ✅ |
| Initial Variable Mapping | `scripts/mapping/02_variable_mapping.py` | `/mnt/g/CERT/r4.2/02_variable_mapping.py` | CERT feature와 연구 변수 초기 매핑 | ⚠️ ❓ |
| Mapping Notebook | `notebooks/02_variable_mapping.ipynb` | `/mnt/g/CERT/r4.2/02_variable_mapping.ipynb` | 변수 매핑 검토 | ⚠️ |
| Mapping Config | `config/variable_mapping.json` | `/mnt/g/CERT/r4.2/variable_mapping.json` | 초기 변수 매핑 설정 | ⚠️ |
| Initial Risk Score | `scripts/legacy/risk_score.py` | `/mnt/g/CERT/r4.2/risk_score.py` | 초기 Risk Score 구현 또는 초안 | ⚠️ ❓ |

현재 `02_variable_mapping` 관련 파일은 **Feature Provenance 검증 이전의 초기 작업**이므로 최종 feature 정의로 사용하지 않는다.

`risk_score.py`는 Bash 실행 기록이 발견되지 않았으므로 정식 구현과 분리하여 `legacy/`에서 보관한다.

## 4. 데이터 및 결과 파일

대용량 CERT 데이터 자체는 Git에 저장하지 않는다.

| 파일/디렉터리 | 실제 위치 | 역할 | Git 관리 |
|---|---|---|---|
| CERT r4.2 | `/mnt/g/CERT/r4.2` | 원본 데이터 및 기존 작업 위치 | ❌ |
| ExtractedData | `/mnt/g/CERT/r4.2/...` | 선행연구 feature extraction 결과 | ❌ |
| DataByWeek | `/mnt/g/CERT/r4.2/...` | extraction 중간 결과 | ❌ |
| Feature extraction log | `/mnt/g/CERT/logs/r42_feature_extraction.log` | 최초 extraction 실행 로그 | ❌ |
| Resume log | `/mnt/g/CERT/logs/r42_resume_step2.log` | Step 2–4 재개 실행 로그 | ❌ |
| Audit Summary TXT | `/mnt/g/CERT/r4.2/audit_summary.txt` | audit 결과 | 작은 복사본만 Git 관리 |
| Audit Summary CSV | `/mnt/g/CERT/r4.2/audit_summary.csv` | 구조화된 audit 결과 | 작은 복사본만 Git 관리 |

Git 관리용 Audit 결과:

`results/audit/`

## 5. 연구 기록 파일

| 파일 | Git 위치 | 역할 |
|---|---|---|
| `PROJECT_OVERVIEW.md` | `docs/PROJECT_OVERVIEW.md` | 연구 목표·방법론·전체 방향 |
| `PROJECT_STATE.md` | `docs/PROJECT_STATE.md` | 실제 진행 과정·현재 위치·다음 작업 |
| `FILE_TRACKER.md` | `docs/FILE_TRACKER.md` | 파일 출처·위치·용도·실행 여부 |
| `cert-fe_environment.yml` | `environment/cert-fe_environment.yml` | Conda 환경 재현 |
| Upstream commit 기록 | `provenance/upstream_commit.txt` | 사용한 선행연구 commit |
| Upstream remote 기록 | `provenance/upstream_remote.txt` | 선행연구 repository 출처 |
| File hash | `provenance/*.sha256` | 실제 사용 파일 동일성 검증 |
| Relevant Bash history | `provenance/bash_history_relevant_*.txt` | 과거 실제 실행 과정 복원 |

## 6. Git 외부에 유지하는 기록

Terminal 작업 기록은 대용량이 될 수 있으므로 Git repository 밖에 보관한다.

```text
/mnt/g/CERT/project_record/session_logs/
```

작업 시작 시:

```bash
script -q -f -a \
/mnt/g/CERT/project_record/session_logs/session_$(date +%Y%m%d_%H%M).log
```

작업 종료 시:

```bash
exit
```

## 7. 현재 Git Repository 구조

```text
cert-risk-adaptive-access-control/
│
├── README.md
├── .gitignore
│
├── docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── PROJECT_STATE.md
│   └── FILE_TRACKER.md
│
├── provenance/
│   ├── upstream_remote.txt
│   ├── upstream_commit.txt
│   ├── upstream_status_*.txt
│   ├── file_hashes_*.sha256
│   └── bash_history_relevant_*.txt
│
├── environment/
│   └── cert-fe_environment.yml
│
├── scripts/
│   ├── extraction_support/
│   │   └── resume_extraction.py
│   ├── audit/
│   │   └── 01_data_audit.py
│   ├── mapping/
│   │   └── 02_variable_mapping.py
│   ├── preprocessing/
│   ├── clustering/
│   ├── anomaly_detection/
│   ├── risk/
│   ├── evaluation/
│   └── legacy/
│       └── risk_score.py
│
├── notebooks/
│   ├── 01_data_check.ipynb
│   └── 02_variable_mapping.ipynb
│
├── config/
│   └── variable_mapping.json
│
└── results/
    └── audit/
        ├── audit_summary.txt
        └── audit_summary.csv
```

## 8. 파일 관리 규칙

1. 선행연구 원본은 `~/cert/src/lcd-cert`에서 유지하고 직접 수정하지 않는다.
2. 본 연구에서 작성한 코드는 `~/cert/research`에서 Git으로 관리한다.
3. 기존에 실제 실행했던 파일은 원래 위치에서 삭제하거나 이동하지 않고 Git repository에 복사한다.
4. 새 Python 코드의 역할이 명확해질 때까지 `scripts/`의 적절한 단계 폴더에 저장한다.
5. 실행하지 않은 코드는 `실행 완료`로 기록하지 않는다.
6. 오래된 초안은 삭제하지 않고 필요하면 `legacy/`로 이동한다.
7. `.ipynb_checkpoints`, `__pycache__` 등 자동생성 파일은 Git에서 제외한다.
8. CERT 원본 데이터와 대용량 extraction 결과는 Git에 올리지 않는다.
9. 파일을 새로 만들거나 이름을 변경하면 이 Tracker도 함께 갱신한다.
10. 작업 종료 시 `PROJECT_STATE.md`와 `FILE_TRACKER.md`를 Git commit한다.

## 9. 앞으로 추가될 파일

다음 단계부터 파일명과 역할을 가능한 한 일치시킨다.

| 예정 단계 | 권장 위치 | 목적 |
|---|---|---|
| Feature Provenance | `scripts/provenance/` 또는 `scripts/mapping/` | 실제 feature 생성식 검증 |
| Preprocessing | `scripts/preprocessing/` | 최종 모델 입력 구성 |
| K-means | `scripts/clustering/` | 군집 구성 및 검증 |
| Isolation Forest | `scripts/anomaly_detection/` | 군집 내부 이상탐지 |
| RuleRisk | `scripts/risk/` | 정책 기반 위험도 |
| FinalRisk | `scripts/risk/` | 위험점수 결합 |
| Evaluation | `scripts/evaluation/` | PR-AUC, Recall, FPR 등 |

새로운 단계를 시작할 때는 **파일을 먼저 만든 뒤 Tracker에 용도를 기록하고 작업을 시작한다.**
