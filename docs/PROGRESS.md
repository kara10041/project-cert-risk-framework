# CERT r4.2 Research — Project State

> **마지막 업데이트:** 2026-09-15  
> **현재 단계:** variable_mapping_v2 확정 및 K-means 투입용 feature matrix 설계 시점 기준

## LATEST

### variable_mapping_v2 확정 및 disk 인코딩 확인 (2026-09-15) — 128개 세션 컬럼 canonical 매핑, feature matrix 설계, Asset 합성 방향 결정

#### D-1. 컬럼 매핑 (*변수 알파벳은 반드시 업데이트 필요*)

- feature_columns_v42_session.csv(128컬럼) + feature_audit_stage1_v42_session.csv(1차 감사) 기반 variable_mapping_v2.xlsx 작성 완료 (mapping / canonical_summary / needs_decision 3개 시트)
- feature_extraction.py 352~353행 확인 → disk 인코딩 확정: disk=1('C:' 로컬)→V_i, disk=2('R:' 이동식매체)→D_i 강한 후보로 격상, disk=0(잔여)→분류 보류
- U_i(비인가 접근 시도), G_i(네트워크 위험) 대체 후보 신규 발견: file_n_exef/http_n_hackf(U_i 후보), email 외부수신자 계열(재검토 필요 — G_i 아닌 D_i 후보로 재분류 제안)

#### D-2. Feature Matrix 설계 (*변수 알파벳은 반드시 업데이트 필요*)

- X_i^BC(K-means 입력 벡터) 1차 설계안 확정: Behavior{D,V,U,L} + Context{T,M}, R_i는 source_absent 유지, G_i는 잠정 제외
- 카운트형 변수는 log1p + StandardScaler, 비율형(T_i)은 원값 유지, ses_start/ses_end는 24시간 순환 특성 반영해 sin/cos 인코딩 채택

#### D-3. Asset 변수 합성 방향

- SL/NK/EX/PG 정책 합성 방식 유지 결정 재확인, 자산 등록부(asset registry) 테이블 기반 합성 방법론 설계 착수

---
### 세션 기록 (2026-09-01) — Feature Provenance 검증 진행 · Session Feature 생성 구조 확인

#### P-1. 128개 Session Feature 생성 구조 확인 완료

- 기존 `sessionr4.2.csv`의 128개 컬럼은 CERT raw log에 원래 존재하는 변수가 아니라, 선행연구의 `feature_extraction.py`를 통해 생성된 session-level feature vector임을 확인하였다.
- 분석 흐름은 다음과 같이 정리된다.

```text
CERT Raw Log
(logon/file/http/email/device/LDAP/psychometric)
        ↓
전처리 및 session 구성
        ↓
feature_extraction.py
        ↓
Session Feature Vector
(128 columns)
```

따라서 현재 연구 대상 feature는 원본 로그 변수가 아니라, 원본 로그를 session 단위로 집계하고 변환한 행동 표현 변수임을 확정하였다.
이는 Tuor et al.(2017)의 structured cybersecurity data stream 기반 feature engineering 방식과 동일하게 raw activity → aggregation → feature vector 생성 구조를 따른다.

#### P-2. Feature Provenance 검증 진행

기존 variable mapping은 컬럼명 기반 의미 추정으로 작성되었으므로 최종 입력 변수로 사용하지 않고, 실제 생성 코드 기반 provenance 검증을 수행하였다.

검증 기준:

항목	확인 내용
Raw source	어떤 CERT 로그에서 유래하는지 확인
Aggregation type	count / mean / ratio / flag / identifier 구분
Generation logic	실제 계산식 확인
Feature role	behavior / context / metadata / label 구분

#### P-3. 주요 Feature 생성식 확인 완료

feature_extraction.py 분석 결과 다음 feature 그룹의 생성 구조를 확인하였다.

Feature 그룹	확인 내용
Session structure	start_with, end_with, concurrent session 관련 생성 방식 확인
Session time	duration, ses_start, ses_end, n_days 계산식 확인
Temporal behavior	업무시간/비업무시간/주말 activity 비율 계산 방식 확인
Activity count	n_allact, n_logon, n_file, n_email, n_http 생성 방식 확인
File behavior	file type별 count 및 file 특성 통계 생성 방식 확인
Email behavior	email activity count 및 email 특성 통계 생성 방식 확인
HTTP behavior	HTTP category별 count 및 URL/content 관련 통계 생성 방식 확인
User context	LDAP 조직정보 및 psychometric feature 연결 구조 확인

#### P-4. Primary Classification 결과와 Feature Provenance 연결

기존 128개 컬럼 Primary Classification 결과를 기반으로, 각 feature의 생성 근거를 추가하는 방향으로 수정하였다.

기존:

Feature Column
        ↓
Canonical Variable Mapping

수정:

Feature Column
        ↓
Feature Provenance 검증
        ↓
Source / Aggregation / Generation 확인
        ↓
Primary Classification 확정
        ↓
Canonical Variable Mapping
Feature 이름만으로 행동 의미를 부여하는 방식을 제거하였다.
실제 생성식 확인 후 연구 변수(D/V/R/U/L 등)에 매핑하는 방향으로 변경하였다.


#### P-5. 미확정 Feature 식별

현재 feature_extraction.py 기준으로 생성 위치가 확인되지 않은 feature를 별도 분리하였다.

Feature	상태	추가 확인
n_usb	미확정	USB 관련 preprocessing 또는 feature 생성 코드 확인 필요
usb_mean_usb_dur	미확정	USB duration 계산식 확인 필요
pc	부분 확인	PC encoding 및 의미 확인 필요
ITAdmin	부분 확인	생성 조건 확인 필요
time category	부분 확인	timestamp → time category 변환 위치 확인 필요

판정:

위 feature는 현재 확인한 feature_extraction.py 단일 파일에서는 직접 생성 코드가 확인되지 않았다.
프로젝트 전체 preprocessing 코드 기준으로 추가 provenance 확인 예정이다.

---

### 세션 기록 (2026-08-27) — Canonical 확정 · 1차 분류 체계 수립

#### C-1. Canonical 변수집합 방향 확정 (Behavior = D,V,R,U,L)
- 불일치 실체: 본문 3.2 Behavior `{F,D,V,P,L}` vs 시나리오 표 `{D,V,R,U,L}`
  - 공통: D,V,L / 본문에만: F,P / 시나리오에만: R,U
- 결정: **정의계층 = 시나리오 집합 {D,V,R,U,L}** 채택
  - F 제외: P(세션패턴)와 신호 중복, feature selection 1순위 탈락
  - P는 Context로 이동: 기호충돌(P_i 규칙점수) 해소 + 복합 파생지표라 candidate 아님
  - R,U는 정의 유지하되 생성계층에서 source absent
- 근거(선행연구): Kim et al.(2019) candidate feature generation,
  Tuor et al.(2017) 동적행동+정적맥락 벡터 구성,
  CERT 표준 악성 시나리오가 U(권한오용)를 핵심 신호로 요구

#### C-2. 순서 전환 — Canonical 매핑 전에 "1차 분류" 선행
- 문제의식: canonical(top-down)과 raw 128컬럼(bottom-up)을 동시에 붙들어 매핑기준 혼란
- 해법: canonical을 배제한 순수 데이터 분류를 먼저 수행 (Kim 2019 candidate generation 순서)

#### C-3. 1차 분류 5축 체계 확정 (선행연구 근거 확보)
| 축 | 내용 | 선행연구 근거 |
|----|------|--------------|
| source | 로그 출처(logon/file/email/http/device...) | Glasser & Lindauer(2013), 표준 |
| agg_type | count / mean / ratio / flag / id | Le et al.(2020) TNSM, statistical vs frequency |
| activity_category | 행동 도메인 범주 | Tuor et al.(2017) 등, 표준 |
| feature_type | **base / derived** (identifier/label 포함) | primary/derived 이상탐지 표준 |
| analytic_role | behavior / context / identifier / label | dynamic vs static context 구분 |
- 폐기: 초기 제안한 3단 granularity(비표준) → 표준 2단 `base/derived`로 교체
- **최우선 인용처: Le, Zincir-Heywood & Heywood (2020), IEEE TNSM**
  — lcd-dal 코드 저자 그룹 + data granularity(세션/일/주) 명시. 축 1·2·4 동시 정당화
  (인용 전 원문 섹션·표 번호 직접 확인 필요)

#### C-4. 방법론적 위치 (vs Chattopadhyay et al. 2018)
- 유사: 로그별 저수준 feature를 표로 조직화(Table II) + feature–시나리오 연결 + 시나리오 지향 지도접근
- 차별: (1) single-day → **session** 단위 세분화
        (2) 데이터→시나리오 직결 → **데이터→canonical 개념변수→시나리오** (한 층 추가)
        (3) 확장방향: 시계열 변화탐지 → **위험점수(FinalRisk)→접근제어(RAdAC)**
- 논문 서술안: "Chattopadhyay et al.(2018)의 로그별 feature 추출·시나리오 연결을 따르되,
  세션 단위 세분화 + 개념변수 조작화 + 접근제어 연결로 확장"

#### 산출물
| 파일 | 내용 | 상태 |
|------|------|------|
| `primary_classification.py` | 128컬럼 5축 자동 태깅 스크립트 | 작성·문법검증 완료, 실행 확인 |
| `primary_classification.csv` | 1차 분류 결과 (128×7) | 생성됨 (`/mnt/g/CERT/r4.2/tmp/`) |
| `variable_mapping_v2.xlsx` | (이전) canonical 포함 분류표 | **보류** — canonical 방향 변경으로 재작성 예정 |

---

### 데이터 감사 기록 (2026-08-25, feature_extraction.py 확인)

### F-1. 분석 단위 = 세션 (확정)
- 근거: get_sessions() (L544), 주석 L541
- 세션 정의: 로그온(act==1)~로그오프(act==2) 한 쌍 = 1 세션
- 0session.pickle shape (77,128) → 77 = 사용자-주(week) 내 세션 수
- 동시세션(concurrent) 카운트 존재 → P(세션패턴) 변수 후보
- 판정: 논문의 "세션 단위 접근제어" 주장과 일치. Phase 0 게이트 통과.

### F-2. 업무시간 기준 불일치 (해결 필요)
- CERT 코드: is_after_whour() (L246) → 업무시간 07:30~17:30 하드코딩
- 최종보고서: 정상 업무시간 09:00~18:00 (시나리오 표 전체)
- 영향: T(시간위험) 변수의 정의적 근거
- 미결정 선택지:
  (a) CERT 7:30~17:30 기준(isafterhour 컬럼) 채택 + 보고서 서술 수정
  (b) 09:00~18:00으로 원시 시각 데이터에서 재계산
- 조치: T 변수 조작화 시점에 확정

### F-3. 레이블 누수 위험 컬럼 식별 (입력 제외 확정)
- http 6분류 (L725): [otherf, socnetf, cloudf, jobf, leakf, hackf]
  - leakf(유출사이트), hackf(해킹사이트), jobf(구직) → 악성 시나리오를
    직접 인코딩. 정상 행동 아님 = 준(準)레이블.
- email (L275~282): Xemail(외부메일), exbccmail(외부BCC) → 반출 신호
- 판정: http_n_leakf / http_n_hackf / http_n_jobf 는 K-means·IF 입력에서
  제외. 평가·해석·시나리오 분석 전용.
  (근거: 로드맵 §1.3, §12 — 미래정보·시나리오 신호 입력 금지 원칙)
- cloudf / usb / disk1·2 / Xemail / exbccmail 은 "반출채널 proxy"로
  별도 검토(입력 여부 매핑 단계에서 판정).

  
## 1. 현재 상태
### 8.25 오전 기준 

| 단계  | 상태  | 핵심 결과 |
| --- | --- | --- |
| 개발환경 구축 | ✅ 완료 | WSL + `cert-fe` |
| 선행연구 repository 확보 | ✅ 완료 | upstream commit `3441da7` 확인 |
| CERT r4.2 Feature Extraction | ✅ 완료 | 73주 데이터 처리 |
| Extraction 재개 작업 | ✅ 완료 | `resume_extraction.py` 사용 |
| Session 결과 생성 | ✅ 완료 | `ExtractedData` 생성 |
| 초기 데이터 확인 | ✅ 완료 | Notebook 존재 |
| Data Audit | ✅ 완료 | 470,611 × 128 확인 |
| 초기 Variable Mapping | ⚠️ 초안 존재 | provenance 검증 전 작성본 |
| Feature Provenance | 🔄 **현재 단계** | 실제 컬럼 생성식 확인 예정 |
| 연구 변수 최종 확정 | ⏳ 대기 | provenance 이후 |
| K-means | ⏳ 대기 | 입력 feature 확정 이후 |
| Isolation Forest | ⏳ 대기 | 군집 구성 이후 |
| RuleRisk / FinalRisk | ⏳ 대기 | 변수 및 가중치 확정 이후 |
| 최종 평가 | ⏳ 대기 | PR-AUC, Recall, FPR 등 |

## 2. 현재 주요 경로

| 구분  | 경로  |
| --- | --- |
| CERT r4.2 데이터 | `/mnt/g/CERT/r4.2` |
| Extraction 로그 | `/mnt/g/CERT/logs` |
| 선행연구 source | `~/cert/src/lcd-cert` |
| 기존 초기 Notebook | `~/cert/notebooks` |
| 본 연구 Git 저장소 | `~/cert/research` |
| 터미널 session log | `/mnt/g/CERT/project_record/session_logs` |
| Conda 분석환경 | `cert-fe` |
| Jupyter 실행 venv | `~/jupyterhub-env` |

## 3. 지금까지의 진행 과정

### 2026-08-02 — 환경 구축 및 Feature Extraction 시작

#### 환경 구성

CERT feature extraction용 conda 환경을 별도로 생성하였다.

```text
conda environment : cert-fe
Python            : 3.8
```

선행연구 repository의 `requirements.txt`를 기준으로 필요한 패키지를 설치하였다.

JupyterHub/JupyterLab은 별도의 venv인 `~/jupyterhub-env`에서 구성하였다. Jupyter 서버 환경과 Notebook kernel은 서로 다를 수 있으므로 향후 분석 환경 확인 시 `sys.executable`을 사용한다.

#### 선행연구 코드 확보

| 항목  | 확인값 |
| --- | --- |
| Repository | `lcd-dal/feature-extraction-for-CERT-insider-threat-test-datasets` |
| Local path | `~/cert/src/lcd-cert` |
| Branch | `main` |
| Commit | `3441da7` |

#### 실제 Feature Extraction 실행

Bash history에서 다음 실행 기록이 확인되었다.

```bash
python ~/cert/src/lcd-cert/feature_extraction.py 2 \
2>&1 | tee /mnt/g/CERT/logs/r42_feature_extraction.log
```

동일 명령의 실행 기록이 여러 차례 존재한다.

초기 데이터 확인용 Notebook도 이 시기에 생성하였다.

`~/cert/notebooks/01_data_check.ipynb`

### Extraction 재개

Feature extraction 작업이 장시간 수행되면서 이미 완료된 작업을 다시 수행하지 않기 위해 `resume_extraction.py`를 사용하였다.

Bash history에서 다음 파일 이동 기록을 확인하였다.

```bash
mv /mnt/g/CERT/r4.2/resume_extraction.py \
~/cert/src/lcd-cert/resume_extraction.py
```

`git status --short` 결과:

```text
?? resume_extraction.py
```

따라서 이 파일은 upstream repository에 포함된 원본 파일이 아니라 **로컬에서 추가된 extraction 보조 스크립트**다.

실제 실행 명령:

```bash
python -u ~/cert/src/lcd-cert/resume_extraction.py 2 \
2>&1 | tee /mnt/g/CERT/logs/r42_resume_step2.log
```

실행 결과:

| 단계  | 결과  |
| --- | --- |
| DataByWeek | 73개 확인 |
| Step 1 | 기존 결과 사용, 건너뜀 |
| Step 2 — Get user list | 완료, 약 1.03분 |
| Step 3 — Convert to numerical | 완료, 약 355.12분 |
| Step 4 — Extract to CSV | 완료, 약 656.44분 |
| 최종 결과 | `ExtractedData` 생성 완료 |

전체 흐름은 다음과 같이 복원하였다.

```text
┌─────────────────────────┐
│ feature_extraction.py   │
│ 선행연구 원본            │
└─────────────────────────┘
            ↓
   Step 1 결과 생성
            ↓
┌─────────────────────────┐
│ resume_extraction.py    │
│ 로컬 추가 보조 스크립트  │
└─────────────────────────┘
            ↓
   Step 2 → Step 3 → Step 4
            ↓
┌─────────────────────────┐
│ ExtractedData 완료      │
└─────────────────────────┘
```

`resume_extraction.py`의 실제 실행 위치는 그대로 유지한다. 동일본은 Git repository의 `scripts/extraction_support/`에서 별도로 관리한다.

### 2026-08-03 — 초기 연구 코드 작성

이 시기에 다음 파일들이 생성되었다.

| 파일  | 역할  | 현재 판단 |
| --- | --- | --- |
| `risk_score.py` | 초기 Risk Score 코드 | 초기 초안, Bash 실행 기록 없음 |
| `01_data_audit.py` | 데이터 구조 및 기본 누수 점검 | 이후 실제 실행 완료 |
| `02_variable_mapping.py` | 연구 변수 매핑 | 초기 버전 |
| `02_variable_mapping.ipynb` | 변수 매핑 분석 | 초기 버전 |
| `variable_mapping.json` | 변수 매핑 설정 | 최종 확정 전 초안 |

이 단계의 variable mapping은 **feature 생성 근거를 완전히 검증하기 전에 작성한 초기안**이므로 현재 최종 입력 변수로 간주하지 않는다.

### 2026-08-14 — Data Audit 완료

`01_data_audit.py`를 Jupyter에서 실행하여 실제 session 데이터 구조를 확인하였다.

#### Audit 결과

| 항목  | 결과  |
| --- | --- |
| 전체 행 | 470,611 |
| 전체 컬럼 | 128 |
| 고유 sessionid | 470,611 |
| 사용자 | 1,000 |
| Week | 0–72 |
| Feature 후보 | 105 |
| Label | `insider` |
| 악성 세션 | 1,114 |
| 악성 비율 | 약 0.2367% |
| 정상 : 악성 | 약 421 : 1 |
| 악성 사용자 | 70  |

`전체 행 수 = 고유 sessionid 수`이므로 현재 추출 데이터는 **1행 = 1세션** 구조로 확인하였다.

`insider` 분포:

```text
0    469497
1        69
2      1013
3        32
```

모델에서는 `insider`를 입력 feature로 사용하지 않고 평가용 ground truth로만 사용한다.

Audit 결과 파일:

| 파일  | 역할  |
| --- | --- |
| `audit_summary.txt` | 텍스트 Audit 결과 |
| `audit_summary.csv` | 구조화된 Audit 결과 |

Git 관리용 복사본은 `results/audit/`에 보관한다.

### 2026-08-25 — 프로젝트 provenance 및 기록 체계 구축

작업 간격이 길어질 때 연구 진행상태와 파일 사용 이력이 사라지는 문제를 방지하기 위해 별도의 기록 체계를 구축하기 시작하였다.

관리 체계:

```text
┌─────────────────────────┐
│ PROJECT_OVERVIEW.md     │
│ 연구 목적·방법론         │
└─────────────────────────┘

┌─────────────────────────┐
│ PROJECT_STATE.md        │
│ 현재 위치·진행 과정      │
└─────────────────────────┘

┌─────────────────────────┐
│ FILE_TRACKER.md         │
│ 파일 출처·용도·실행 여부 │
└─────────────────────────┘

┌─────────────────────────┐
│ Git History             │
│ 코드 변경 이력           │
└─────────────────────────┘

┌─────────────────────────┐
│ Session Log             │
│ 실제 터미널 명령·출력    │
└─────────────────────────┘
```

Conda 환경도 `cert-fe_environment.yml`로 저장하였다.

Bash history를 분석하여 실제 extraction 실행 과정과 `resume_extraction.py`의 출처를 복원하였다.

## 4. 현재까지 확정된 사항

1. Feature extraction의 upstream 기준점은 commit `3441da7`이다.
2. `feature_extraction.py`는 선행연구 원본이며 실제 extraction에 사용되었다.
3. `resume_extraction.py`는 upstream 원본이 아닌 로컬 추가 파일이며 실제 extraction 재개에 사용되었다.
4. 최종 extraction 결과는 470,611개의 session으로 구성된다.
5. 실제 데이터에는 총 128개 컬럼이 존재한다.
6. 이 중 현재 Audit 기준 feature 후보는 105개다.
7. `insider`는 학습 입력이 아닌 평가용 label로 사용한다.
8. CERT r4.2는 정상:악성 비율이 약 421:1인 극심한 불균형 데이터다.
9. 초기 `variable_mapping.json`은 최종 매핑이 아니다.
10. K-means를 실행하기 전에 feature provenance 검증이 필요하다.

## 5. 현재 미확정 사항

| 항목  | 확인해야 할 내용 |
| --- | --- |
| 128개 컬럼 의미 | 실제 source와 생성식 |
| 105개 feature | 모델 입력 가능 여부 |
| D/V/F/T/P | 실제 CERT feature와 최종 매핑 |
| `risk_score.py` | 과거 초안의 정확한 목적과 사용 여부 |
| `02_variable_mapping.py` | 실제 실행 여부 및 현재 유효성 |
| `insider` 1/2/3 | 각 CERT 공격 scenario와의 대응 |
| Asset 변수 | r4.2에서 직접 관측 가능한 범위 |
| U/L/G/M 등 | 직접 feature 또는 타당한 proxy 존재 여부 |
| 최종 가중치 | 실험 및 정책 기준에 따라 추후 결정 |
| 군집 수 K | 실제 clustering 검증 후 결정 |
| 위험 임계값 | 실제 score 분포 및 실험 후 결정 |

## 6. 현재 단계

현재 작업은 **Feature Provenance 검증**이다.

목표는 128개 컬럼 전체를 무조건 모델에 넣는 것이 아니라 다음 연결관계를 확정하는 것이다.

```text
┌──────────────────────────┐
│ 128개 실제 컬럼          │
└──────────────────────────┘
             ↓
┌──────────────────────────┐
│ 원천 CERT 데이터 확인     │
└──────────────────────────┘
             ↓
┌──────────────────────────┐
│ feature_extraction.py    │
│ 생성 함수·집계식 확인     │
└──────────────────────────┘
             ↓
┌──────────────────────────┐
│ 실제 의미 확정           │
│ direct / proxy / metadata│
└──────────────────────────┘
             ↓
┌──────────────────────────┐
│ 연구 변수 최종 매핑       │
└──────────────────────────┘
```

## 7. 다음 작업

다음 세션에서는 아래 순서대로 진행한다.

1. `feature_extraction.py`의 주요 feature 생성 함수를 확인한다.
2. 128개 컬럼을 source/category 수준으로 분류한다.
3. 실제 모델 후보 feature를 우선적으로 상세 검증한다.
4. 각 후보를 `direct / proxy / metadata / label`로 구분한다.
5. 기존 `variable_mapping.json`과 비교한다.
6. 잘못된 기존 해석을 수정한다.
7. 연구용 최종 feature set을 확정한다.
8. 이후에만 K-means 전처리 및 clustering 단계로 이동한다.

**-> 다음 시작점:  `feature_extraction.py`의 실제 feature 생성 구조 확인**
