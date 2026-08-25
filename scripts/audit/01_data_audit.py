# %% [markdown]
# # 01_data_audit — sessionr4.2.csv 감사 (로드맵 Phase 0~1)
# JupyterLab에서 셀(# %%) 단위로 실행하세요.

# %%
import pandas as pd
import numpy as np

PATH = "/mnt/g/CERT/r4.2/ExtractedData/sessionr4.2.csv"   # 경로 맞게 수정

# 258MB — 한 번에 읽어도 되지만, 메모리 빡세면 nrows=100000 로 먼저 구조만 확인
df = pd.read_csv(PATH)
print("shape:", df.shape)          # (세션 수, 컬럼 수)
df.head()

# %% [markdown]
# ## 1. 컬럼 전체 목록 — 이걸 그대로 복사해서 나(Claude)한테 주면 9변수 매핑을 확정해줌
# %%
for i, c in enumerate(df.columns):
    print(f"{i:3d}  {c:30s}  {str(df[c].dtype):10s}  예시={df[c].iloc[0]}")

# %% [markdown]
# ## 2. 컬럼을 역할별로 자동 분류 (info / label / context / feature)
# 이름 규칙으로 나눕니다. '미분류'로 뜨는 건 나한테 알려주세요.
# %%
INFO_COLS  = ['sessionid','day','week','starttime','endtime','user','pc',
              'project','role','b_unit','f_unit','dept','team','ITAdmin']
PSYCH_COLS = ['O','C','E','A','N']                       # OCEAN 성격점수
LABEL_COLS = [c for c in df.columns if c in ('insider','scenario')]
CTX_FLAGS  = ['isworkhour','isafterhour','isweekday','isweekend','isweekendafterhour']

known = set(INFO_COLS) | set(PSYCH_COLS) | set(LABEL_COLS) | set(CTX_FLAGS)
feature_cols = [c for c in df.columns if c not in known]

print("── LABEL :", LABEL_COLS)
print("── INFO  :", [c for c in INFO_COLS if c in df.columns])
print("── PSYCH :", [c for c in PSYCH_COLS if c in df.columns])
print("── CTX flag:", [c for c in CTX_FLAGS if c in df.columns])
print(f"── FEATURE 후보 ({len(feature_cols)}개):")
print(feature_cols)

# %% [markdown]
# ## 3. 한 행의 단위 = 세션인지 확인 (로드맵 Phase 0 게이트)
# %%
print("총 행:", len(df))
print("고유 sessionid:", df['sessionid'].nunique() if 'sessionid' in df else 'N/A')
print("→ 두 값이 같으면 한 행 = 한 세션 (정상)")
print("고유 user:", df['user'].nunique())
if 'week' in df:
    print("week 범위:", df['week'].min(), "~", df['week'].max())
if 'starttime' in df:
    print("기간:", df['starttime'].min(), "~", df['starttime'].max())

# %% [markdown]
# ## 4. 라벨 분포 (정상 vs 악성) — 불균형 정도 확인
# insider 컬럼: 0=정상, 1/2/3=시나리오 번호
# %%
lab = 'insider' if 'insider' in df else LABEL_COLS[0]
print("insider 값별 세션 수:")
print(df[lab].value_counts().sort_index())
y = (df[lab] > 0)
print(f"\n악성 세션: {y.sum()} / 전체 {len(df)}  ({100*y.mean():.4f}%)")
print(f"불균형 비율(정상:악성) ≈ {int((~y).sum()/max(y.sum(),1))} : 1")
print("악성 사용자 수:", df.loc[y, 'user'].nunique())

# %% [markdown]
# ## 5. 누수(leakage) 점검 — 미래정보/정답이 피처에 섞였는지
# feature_cols 안에 insider/scenario 같은 라벨성 컬럼이 없어야 함
# %%
suspicious = [c for c in feature_cols
              if any(k in c.lower() for k in ('insider','scenario','malicious','label','answer'))]
print("의심 컬럼(있으면 피처에서 제외해야 함):", suspicious if suspicious else "없음 ✅")

# %% [markdown]
# ## 6. 결측 · 0비율 · 분포(긴 꼬리) 확인 — 전처리 방식 결정 근거
# %%
num = df[feature_cols].select_dtypes(include=[np.number])
audit = pd.DataFrame({
    'missing_%': (num.isna().mean()*100).round(2),
    'zero_%':    ((num==0).mean()*100).round(2),
    'nunique':   num.nunique(),
    'median':    num.median().round(2),
    'p95':       num.quantile(0.95).round(2),
    'p99':       num.quantile(0.99).round(2),
    'max':       num.max().round(2),
})
audit['tail_ratio(max/p99)'] = (audit['max']/audit['p99'].replace(0,np.nan)).round(1)
audit = audit.sort_values('tail_ratio(max/p99)', ascending=False)
print("긴 꼬리 상위 (극단값 큰 count 변수 → log1p/RobustScaler 후보):")
audit.head(20)

# %% [markdown]
# ## 7. 감사 요약 저장
# %%
audit.to_csv("audit_summary.csv")
with open("audit_summary.txt","w") as f:
    f.write(f"rows={len(df)}, cols={df.shape[1]}, users={df['user'].nunique()}\n")
    f.write(f"malicious_sessions={int(y.sum())} ({100*y.mean():.4f}%)\n")
    f.write(f"feature_cols={feature_cols}\n")
print("저장 완료: audit_summary.csv / audit_summary.txt")
