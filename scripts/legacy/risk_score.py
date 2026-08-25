#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Risk-scoring layer on top of CERT features (roadmap Phase 4~7).

파이프라인:
  X^BC --KMeans--> cluster g
  cluster별 median/MAD 기준선 --modified z-score--> VR (변수별 위험도 0~1)
  VR --가중합--> BehaviorRisk / ContextRisk / AssetRisk --> RuleRisk
  cluster별 IsolationForest --> AnomalyScore(0~1)
  FinalRisk = lambda*RuleRisk + (1-lambda)*AnomalyScore
  cluster별 분위수 임계값 --> Low/Medium/High/Critical

주의:
  - 기준선(median/MAD)과 IF는 반드시 "정상 학습 세션"만으로 fit 한다(악성 오염 금지).
  - 임계값은 "정상 FinalRisk 분포의 분위수"로 잡는다(로드맵 Phase 7).
  - 가중치/lambda/분위수는 고정 정답이 아니라 검증셋에서 민감도 분석할 설계값이다.
  - CERT r4.2 에는 Asset(SL/NK/EX/PG)이 없으므로 AssetRisk 는
    (a) gamma=0 으로 제외하거나 (b) 합성 프록시로 채운 뒤 한계로 명시한다.
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler


# ---------------------------------------------------------------------------
# 0. 설정: 변수 매핑 · 위험 방향 · 가중치 (검증셋에서 조정할 초기 설계값)
# ---------------------------------------------------------------------------
# 추출 CSV의 실제 컬럼명을 로드맵 변수에 매핑해서 채우세요.
# 예시일 뿐이며, sessionr4.2.csv 의 컬럼을 보고 확정해야 합니다.
BEHAVIOR_COLS = ["n_file", "n_http", "n_logon", "usb_count", "logseq_dev"]   # D,V,F,U,L 대응
CONTEXT_COLS  = ["isafterhour", "ses_start", "pc"]                            # T,P,M 대응
ASSET_COLS    = []   # r4.2엔 없음. 합성 프록시를 넣거나 비워두고 gamma=0.

# 위험 방향: +1 = 값이 클수록 위험, -1 = 작을수록 위험(예: Need-to-Know 충족도)
# 반드시 "데이터 결과가 아니라 변수 정의 단계"에서 고정할 것(로드맵 Phase 4).
DIRECTION = {c: 1 for c in BEHAVIOR_COLS + CONTEXT_COLS + ASSET_COLS}

# 축 내부 가중치(합=1 권장) / 축 간 가중치 / 최종 결합 lambda
W_WITHIN = {**{c: 1/len(BEHAVIOR_COLS) for c in BEHAVIOR_COLS},
            **{c: 1/len(CONTEXT_COLS)  for c in CONTEXT_COLS},
            **{c: (1/len(ASSET_COLS) if ASSET_COLS else 0) for c in ASSET_COLS}}
ALPHA, BETA, GAMMA = 0.30, 0.20, 0.50      # B / C / A  (ASSET 없으면 재정규화)
LAMBDA = 0.40                              # FinalRisk = LAMBDA*Rule + (1-LAMBDA)*Anomaly
EPS = 1e-9


# ---------------------------------------------------------------------------
# 1. 군집 기준선 (정상 학습 세션만)  — roadmap 2.2
# ---------------------------------------------------------------------------
def fit_cluster_baselines(X_normal: pd.DataFrame, clusters: np.ndarray, cols):
    """군집별 median/MAD 저장. return: {g: {'median': s, 'mad': s}}"""
    baselines = {}
    df = X_normal[cols].copy()
    df["_g"] = clusters
    for g, grp in df.groupby("_g"):
        med = grp[cols].median()
        mad = (grp[cols] - med).abs().median()
        baselines[g] = {"median": med, "mad": mad}
    return baselines


def variable_risk(X: pd.DataFrame, clusters: np.ndarray, baselines, cols):
    """modified z-score -> VR in [0,1].  roadmap 2.2 식 그대로."""
    out = np.zeros((len(X), len(cols)))
    for i, (idx, row) in enumerate(X[cols].iterrows()):
        g = clusters[i]
        b = baselines.get(g)
        if b is None:                       # 학습에 없던 군집이면 0 처리
            continue
        m, mad = b["median"], b["mad"]
        mz = 0.6745 * (row - m) / (mad + EPS)            # modified z-score
        vr = np.clip([DIRECTION[c] for c in cols] * mz / 3.5, 0, 1)
        out[i] = vr.values
    return pd.DataFrame(out, columns=cols, index=X.index)


# ---------------------------------------------------------------------------
# 2. RuleRisk  — roadmap 2.3
# ---------------------------------------------------------------------------
def rule_risk(VR: pd.DataFrame):
    def axis_risk(axis_cols):
        if not axis_cols:
            return pd.Series(0.0, index=VR.index)
        w = np.array([W_WITHIN[c] for c in axis_cols])
        w = w / (w.sum() + EPS)
        return VR[axis_cols].values @ w
    b = axis_risk(BEHAVIOR_COLS)
    c = axis_risk(CONTEXT_COLS)
    a = axis_risk(ASSET_COLS)
    a_present = 1.0 if ASSET_COLS else 0.0
    alpha, beta, gamma = ALPHA, BETA, GAMMA * a_present
    s = alpha + beta + gamma
    alpha, beta, gamma = alpha/s, beta/s, gamma/s        # Asset 없으면 재정규화
    return pd.Series(alpha*b + beta*c + gamma*a, index=VR.index)


# ---------------------------------------------------------------------------
# 3. 군집별 Isolation Forest  — roadmap Phase 5 (IF-CLUSTER)
# ---------------------------------------------------------------------------
def fit_cluster_iforest(X_normal: pd.DataFrame, clusters: np.ndarray, cols,
                        random_state=42, n_estimators=300):
    """군집별 IF + 정상 점수 분위수(정규화용) 저장."""
    models = {}
    for g in np.unique(clusters):
        Xg = X_normal[cols].values[clusters == g]
        if len(Xg) < 50:                    # 표본 부족 군집은 기록만(로드맵 Phase5 완료기준)
            models[g] = None
            continue
        clf = IsolationForest(n_estimators=n_estimators, random_state=random_state)
        clf.fit(Xg)
        # score_samples: 높을수록 정상 → 부호 뒤집어 "높을수록 위험"으로
        raw = -clf.score_samples(Xg)
        q01, q99 = np.percentile(raw, 1), np.percentile(raw, 99)   # train 분위수 저장
        models[g] = {"clf": clf, "q01": q01, "q99": q99}
    return models


def anomaly_score(X: pd.DataFrame, clusters: np.ndarray, models, cols):
    out = np.zeros(len(X))
    for g, m in models.items():
        mask = clusters == g
        if m is None or mask.sum() == 0:
            continue
        raw = -m["clf"].score_samples(X[cols].values[mask])
        norm = (raw - m["q01"]) / (m["q99"] - m["q01"] + EPS)      # test는 transform만
        out[mask] = np.clip(norm, 0, 1)
    return pd.Series(out, index=X.index)


# ---------------------------------------------------------------------------
# 4. FinalRisk + 군집별 임계값/등급  — roadmap 2.3 / Phase 7
# ---------------------------------------------------------------------------
def final_risk(rule: pd.Series, anomaly: pd.Series, lam=LAMBDA):
    return lam * rule + (1 - lam) * anomaly


def fit_cluster_thresholds(final_normal: pd.Series, clusters_normal: np.ndarray,
                           q=(0.90, 0.95, 0.99)):
    """정상 FinalRisk 분포의 분위수로 군집별 tau1,tau2,tau3."""
    th = {}
    df = pd.DataFrame({"f": final_normal.values, "g": clusters_normal})
    for g, grp in df.groupby("g"):
        th[g] = np.quantile(grp["f"], q)     # (tau1, tau2, tau3)
    return th


def classify(final: pd.Series, clusters: np.ndarray, thresholds):
    labels, actions = [], []
    amap = {"Low": "Allow", "Medium": "Step-up MFA",
            "High": "Restrict", "Critical": "Block"}
    for i, f in enumerate(final.values):
        t = thresholds.get(clusters[i])
        if t is None:
            labels.append("Low"); actions.append(amap["Low"]); continue
        t1, t2, t3 = t
        lv = "Low" if f < t1 else "Medium" if f < t2 else "High" if f < t3 else "Critical"
        labels.append(lv); actions.append(amap[lv])
    return pd.DataFrame({"FinalRisk": final.values,
                         "grade": labels, "action": actions}, index=final.index)


# ---------------------------------------------------------------------------
# 사용 예 (노트북 04_risk.ipynb 흐름)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # df = pd.read_csv("ExtractedData/sessionr4.2.csv")
    # feat = BEHAVIOR_COLS + CONTEXT_COLS + ASSET_COLS
    # train/valid/test 는 week 기준 시간 분할 (example_anomaly_detection.py 참고)
    # normal = train[train.insider == 0]
    #
    # scaler = RobustScaler().fit(normal[feat])            # train에만 fit
    # km = KMeans(n_clusters=4, random_state=42).fit(scaler.transform(normal[feat]))
    #
    # g_norm = km.predict(scaler.transform(normal[feat]))
    # base   = fit_cluster_baselines(normal, g_norm, feat)
    # ifm    = fit_cluster_iforest(normal, g_norm, feat)
    #
    # VRn    = variable_risk(normal, g_norm, base, feat)
    # fr_n   = final_risk(rule_risk(VRn), anomaly_score(normal, g_norm, ifm, feat))
    # thr    = fit_cluster_thresholds(fr_n, g_norm)
    #
    # # ---- test 평가 ----
    # g_te = km.predict(scaler.transform(test[feat]))
    # VRt  = variable_risk(test, g_te, base, feat)
    # fr_t = final_risk(rule_risk(VRt), anomaly_score(test, g_te, ifm, feat))
    # res  = classify(fr_t, g_te, thr)
    # from sklearn.metrics import roc_auc_score
    # print(roc_auc_score(test.insider > 0, fr_t))
    print("import 해서 사용하세요. 위 주석 블록이 노트북 흐름 예시입니다.")
