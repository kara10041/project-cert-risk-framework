# %% [markdown]
# # 02_variable_mapping — 추출 컬럼 → D/V/R/U/L/T/P/G/M 확정
# 아래 리스트를 **직접** 채우세요. (feature_extraction.py 정의 + 감사 셀1 헤더 대조)
# 이 코드는 채운 결과가 실제 컬럼과 맞는지 검증하고 매핑표를 출력만 합니다.

# %%
import pandas as pd

PATH = "/mnt/g/CERT/r4.2/ExtractedData/sessionr4.2.csv"
cols = pd.read_csv(PATH, nrows=0).columns.tolist()   # 헤더만 빠르게 읽기
print(f"총 {len(cols)}개 컬럼")

# %% [markdown]
# ## 여기를 채우세요 — 각 변수에 해당하는 실제 컬럼명을 리스트로.
# 한 변수에 여러 컬럼을 합칠 수도, 소스에 없으면 [] 로 비워둘 수도 있음.
# (예: R, U 는 r4.2에 없으므로 [] 로 두고 합성 여부는 나중에 결정)

# %%
MAPPING = {
    # ── Behavior ──
    "D_download": [],   # 다운로드/복사 (r4.2엔 직접 없음 → cloudf/usb 등으로 근사할지 결정)
    "V_view":     [],   # 열람 (n_file / n_http 계열)
    "F_freq":     [],   # 접속/로그인 빈도 (n_logon 등)
    "P_pattern":  [],   # 세션 패턴 (duration / n_concurrent_sessions 등)
    "U_unauth":   [],   # 비인가 접근 시도 (r4.2엔 없음)
    "L_logseq":   [],   # 로그 순서 이탈 (직접 없음 → 파생 여부 결정)
    # ── Context ──
    "T_time":     [],   # 시간 위험 (isafterhour / isweekend / ses_start 등)
    "G_geo":      [],   # 위치/IP (r4.2엔 없음, pc 정도)
    "M_machine":  [],   # 기기 위험 (pc / usb 관련)
    # ── Asset (r4.2 없음: 합성 규칙은 별도 단계) ──
    "SL": [], "NK": [], "EX": [], "PG": [],
}

# %% [markdown]
# ## 검증 + 매핑표 출력 (수정 없이 그대로 실행)
# %%
def validate(mapping, cols):
    colset = set(cols)
    rows, used, missing = [], [], []
    for var, assigned in mapping.items():
        for c in assigned:
            if c not in colset:
                missing.append((var, c))
        used += assigned
        rows.append({"variable": var,
                     "n_cols": len(assigned),
                     "columns": ", ".join(assigned) if assigned else "(비어있음)"})
    table = pd.DataFrame(rows)
    print("=== 매핑표 ===")
    print(table.to_string(index=False))

    if missing:
        print("\n⚠ 존재하지 않는 컬럼(오타?):")
        for v, c in missing:
            print(f"   {v}: {c}")
    empty_vars = [v for v, a in mapping.items() if not a]
    if empty_vars:
        print("\nℹ 비어있는 변수(의도적 미매핑인지 확인):", empty_vars)

    dup = [c for c in set(used) if used.count(c) > 1]
    if dup:
        print("\n⚠ 두 변수에 중복 배정된 컬럼:", dup)

    unmapped = sorted(colset - set(used))
    print(f"\n미사용 컬럼 {len(unmapped)}개(피처로 안 쓸 것들 확인):")
    print(unmapped)
    return table

mapping_table = validate(MAPPING, cols)

# %% [markdown]
# ## 확정되면 저장 → 다음 단계(risk_score.py)에서 이 매핑을 불러 씀
# %%
import json
with open("variable_mapping.json", "w", encoding="utf-8") as f:
    json.dump(MAPPING, f, ensure_ascii=False, indent=2)
mapping_table.to_csv("variable_mapping.csv", index=False)
print("저장: variable_mapping.json / variable_mapping.csv")
