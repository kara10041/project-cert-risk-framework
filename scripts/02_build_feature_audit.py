import pandas as pd

src = "/mnt/g/CERT/r4.2/tmp/0session.pickle"
out = "/home/jeonghwa/cert/research/output/feature_audit_stage1_v42_session.csv"

df = pd.read_pickle(src)

rows = []

for i, c in enumerate(df.columns):

    # R1. 128개 컬럼의 전체 구조
    if 0 <= i <= 17:
        r1 = "session_time_pc"
    elif 18 <= i <= 28:
        r1 = "user_metadata"
    elif 29 <= i <= 126:
        r1 = "activity_feature"
    elif i == 127:
        r1 = "label"
    else:
        r1 = "unknown"

    # R2. activity feature의 source
    if i == 29:
        r2 = "all_activity"
    elif i == 30:
        r2 = "logon"
    elif 31 <= i <= 32:
        r2 = "usb"
    elif 33 <= i <= 81:
        r2 = "file"
    elif 82 <= i <= 91:
        r2 = "email"
    elif 92 <= i <= 126:
        r2 = "http"
    else:
        r2 = ""

    # R3. 현재 확인된 Context 후보
    context_map = {
        "isworkhour": "T",
        "isafterhour": "T",
        "isweekend": "T",
        "isweekendafterhour": "T",
        "n_days": "P",
        "duration": "P",
        "n_concurrent_sessions": "P",
        "start_with": "P/L_review",
        "end_with": "P/L_review",
        "ses_start": "T/P",
        "ses_end": "T/P",
    }

    r3 = context_map.get(c, "")

    # R4. 제외 또는 검토 대상
    if c == "insider":
        r4_status = "EXCLUDE"
        r4_reason = "ground-truth label; label leakage"
    elif c in ["user", "sessionid"]:
        r4_status = "EXCLUDE"
        r4_reason = "identifier; numeric distance has no behavioral meaning"
    elif c in [
        "role", "b_unit", "f_unit", "dept", "team",
        "ITAdmin", "O", "C", "E", "A", "N"
    ]:
        r4_status = "EXCLUDE_FROM_BC"
        r4_reason = "user metadata/profile; not Behavior+Context input"
    elif c in ["starttime", "endtime", "day", "week"]:
        r4_status = "REVIEW"
        r4_reason = "time/order metadata; raw numeric use in K-means requires review"
    elif c == "pc":
        r4_status = "REVIEW"
        r4_reason = "PC category; cannot directly equate to G or M"
    else:
        r4_status = "KEEP_OR_REVIEW"
        r4_reason = ""

    rows.append({
        "index": i,
        "column": c,
        "dtype": str(df[c].dtype),
        "R1_structure_group": r1,
        "R2_activity_source": r2,
        "R3_context_mapping": r3,
        "R4_exclusion_status": r4_status,
        "R4_exclusion_reason": r4_reason
    })

audit = pd.DataFrame(rows)

audit.to_csv(
    out,
    index=False,
    encoding="utf-8-sig"
)

print("저장 완료:", out)
print("행 수:", len(audit))
print("컬럼 수:", len(audit.columns))
print()
print(audit.head(35).to_string(index=False))
