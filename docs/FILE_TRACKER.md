# CERT r4.2 Research — File Tracker

> 이 문서는 “이 파일이 무엇이고, 실제로 사용했는가?”를 추적하기 위함.  
> 새 `.py`, `.ipynb`, `.json` 또는 주요 결과 파일이 생기면 반드시 이 문서에 추가한다.

## 1. 파일 상태 구분

| 상태           | 의미                             |
| ------------ | ------------------------------ |
| `RUN`        | 실제 실행 기록 또는 결과가 확인된 파일         |
| `REF`        | 참고용 또는 연구에 사용된 비실행 파일          |
| `DRAFT`      | 초기 초안으로 현재 유효성 재검토가 필요한 파일     |
| `UNVERIFIED` | 파일은 존재하지만 실제 실행 여부를 확인하지 못한 파일 |
| `UPSTREAM`   | 선행연구 원본으로 직접 수정하지 않는 파일        |
| `EXCLUDE`    | 자동생성 파일 또는 Git 관리 대상이 아닌 파일    |

## 2. 선행연구 및 Feature Extraction

| 단계                        | 파일                                | 실제 위치                                                 | 출처                         | 용도                           | 상태               |
| ------------------------- | --------------------------------- | ----------------------------------------------------- | -------------------------- | ---------------------------- | ---------------- |
| Feature Extraction        | `feature_extraction.py`           | `~/cert/src/lcd-cert/feature_extraction.py`           | lcd-dal upstream `3441da7` | CERT r4.2 feature extraction | `UPSTREAM / RUN` |
| Temporal Representation   | `temporal_data_representation.py` | `~/cert/src/lcd-cert/temporal_data_representation.py` | lcd-dal upstream           | 시간 단위 데이터 표현                 | `UPSTREAM`       |
| Example Anomaly Detection | `example_anomaly_detection.py`    | `~/cert/src/lcd-cert/example_anomaly_detection.py`    | lcd-dal upstream           | 선행연구 anomaly detection 예제    | `UPSTREAM`       |
| Example Classification    | `example_classification.py`       | `~/cert/src/lcd-cert/example_classification.py`       | lcd-dal upstream           | 선행연구 classification 예제       | `UPSTREAM`       |
| Extraction Resume         | `resume_extraction.py`            | `~/cert/src/lcd-cert/resume_extraction.py`            | 로컬 추가                      | 기존 Step 1을 재사용하고 Step 2–4 재개 | `RUN`            |

## 3. 본 연구 코드 및 Notebook

| 단계                       | Git 관리 파일                                | 기존/실제 위치                                     | 용도                           | 상태                   |
| ------------------------ | ---------------------------------------- | -------------------------------------------- | ---------------------------- | -------------------- |
| Initial Data Check       | `notebooks/01_data_check.ipynb`          | `~/cert/notebooks/01_data_check.ipynb`       | extraction 결과 초기 확인          | `REF`                |
| Data Audit               | `scripts/audit/01_data_audit.py`         | `/mnt/g/CERT/r4.2/01_data_audit.py`          | 행·컬럼·label·불균형·기본 leakage 점검 | `RUN`                |
| Initial Variable Mapping | `scripts/mapping/02_variable_mapping.py` | `/mnt/g/CERT/r4.2/02_variable_mapping.py`    | CERT feature와 연구 변수 초기 매핑    | `DRAFT / UNVERIFIED` |
| Mapping Notebook         | `notebooks/02_variable_mapping.ipynb`    | `/mnt/g/CERT/r4.2/02_variable_mapping.ipynb` | 변수 매핑 검토                     | `DRAFT`              |
| Mapping Config           | `config/variable_mapping.json`           | `/mnt/g/CERT/r4.2/variable_mapping.json`     | 초기 변수 매핑 설정                  | `DRAFT`              |
| Initial Risk Score       | `scripts/legacy/risk_score.py`           | `/mnt/g/CERT/r4.2/risk_score.py`             | 초기 Risk Score 구현 또는 초안       | `DRAFT / UNVERIFIED` |

