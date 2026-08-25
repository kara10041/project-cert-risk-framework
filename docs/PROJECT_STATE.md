# CERT r4.2 Research Project State

## 마지막 업데이트
2026-08-25

## 현재 단계
- CERT r4.2 feature extraction 완료
- 01_data_audit.py 실행 완료
- 데이터 크기: 470,611 sessions × 128 columns
- Feature 후보: 105개
- 현재 단계: feature provenance 검증

## 지금까지 확인한 것
- 1행 = 1 session
- user = 1,000명
- week = 0~72
- insider 악성 세션 = 1,114개
- 정상:악성 ≈ 421:1
- insider는 학습 feature가 아니라 평가 label로 사용

## 현재 연구 방향
- 선행연구의 feature extraction 결과는 그대로 사용
- 실제 컬럼 의미와 생성식을 feature_extraction.py에서 검증
- 이후 연구용 D/V/F/T/P 등으로 재분류
- K-means → 군집 기준선
- Isolation Forest → 군집 내 anomaly score
- RuleRisk + AnomalyScore → FinalRisk

## 현재 확인해야 하는 것
1. feature_extraction.py 원본 위치 및 버전 확인
2. 128개 컬럼 source provenance 분류
3. 핵심 feature 생성식 확인
4. 연구 변수 매핑 확정

## 다음 작업 시작점
feature_extraction.py에서 다음 함수 확인:
- file_process
- http_process
- email_process
- f_stats_calc
- f_calc_subfeatures
- f_calc

## 주의사항
- n_file을 단순히 '파일 열람 수'라고 해석하면 안 됨
- http_n_cloudf를 '다운로드 수'라고 바로 해석하면 안 됨
- 실제 extraction 코드에서 의미를 확인한 뒤 연구 변수에 매핑할 것
