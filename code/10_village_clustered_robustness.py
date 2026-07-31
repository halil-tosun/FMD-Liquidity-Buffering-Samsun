# -*- coding: utf-8 -*-
"""
10_village_clustered_robustness.py
---------------------------------------------------------------------------
Produces Table A2: village-clustered standard errors for the two
explanatory variables central to the manuscript's hypotheses and
control-variable discussion (net household financial liquidity and
government agricultural support), in both the OLS (Table 4a) and
fractional logit (Table 4b) main-effects specifications.

Motivation: the underlying survey was stratified by sampling stratum,
and farms are nested within villages (koy) -- 193 villages for 286
farms, with up to 15 farms sharing a village. The primary analyses
(scripts 03) report White (HC1) heteroskedasticity-robust standard
errors, which do not account for possible within-village correlation
of unobservables. This script re-estimates cluster-robust (CR1)
standard errors clustered at the village level, using the identical
point estimates (beta) as Table 4a/4b -- only the variance estimator
changes -- and reports both side by side for direct comparison.

This script does not alter any point estimate, coefficient, or
conclusion reported elsewhere in the package; it is an additional
sensitivity check on inference only.
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd
from scipy import stats

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

import importlib
_reg = importlib.import_module("03_regression_models")

TARGET_VARS = ["net_liquidity_try_z", "gov_support_try_z"]
TARGET_LABELS = {
    "net_liquidity_try_z": "Net liquidity (z)",
    "gov_support_try_z": "Government support (z)",
}


def cluster_robust_ols(X, y, cluster):
    """CR1 cluster-robust variance for OLS, clustered on `cluster`."""
    Xm = X.values.astype(float)
    n, k = Xm.shape
    XtX_inv = np.linalg.pinv(Xm.T @ Xm)
    beta = XtX_inv @ Xm.T @ y
    resid = y - Xm @ beta

    groups = pd.unique(cluster)
    G = len(groups)
    meat = np.zeros((k, k))
    for g in groups:
        idx = np.where(cluster == g)[0]
        s = Xm[idx].T @ resid[idx]
        meat += np.outer(s, s)
    c = (G / (G - 1)) * ((n - 1) / (n - k))
    V = c * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))
    t_stat = beta / se
    p_val = 2 * (1 - stats.t.cdf(np.abs(t_stat), df=G - 1))
    return beta, se, p_val, G


def cluster_robust_fl(X, y, cluster):
    """CR1 cluster-robust sandwich variance for the fractional logit QMLE,
    clustered on `cluster`. Reuses the exact same IRLS fit as
    03_regression_models.fractional_logit_qmle (same beta), replacing only
    the meat of the sandwich with cluster-summed scores."""
    Xm = X.values.astype(float)
    n, k = Xm.shape
    beta = np.zeros(k)
    for _ in range(200):
        eta = np.clip(Xm @ beta, -30, 30)
        mu = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), 1e-8, None)
        z = eta + (y - mu) / w
        WX = Xm * w[:, None]
        beta_new = np.linalg.pinv(Xm.T @ WX) @ (Xm.T @ (w * z))
        if np.max(np.abs(beta_new - beta)) < 1e-12:
            beta = beta_new
            break
        beta = beta_new

    eta = np.clip(Xm @ beta, -30, 30)
    mu = 1.0 / (1.0 + np.exp(-eta))
    w = np.clip(mu * (1 - mu), 1e-8, None)
    WX = Xm * w[:, None]
    bread = np.linalg.pinv(Xm.T @ WX)
    resid = y - mu
    score_i = Xm * resid[:, None]  # per-observation score, same convention as HC1 meat in 03_regression_models

    groups = pd.unique(cluster)
    G = len(groups)
    meat = np.zeros((k, k))
    for g in groups:
        idx = np.where(cluster == g)[0]
        s = score_i[idx].sum(axis=0)
        meat += np.outer(s, s)
    V = bread @ meat @ bread
    se = np.sqrt(np.diag(V))
    t_stat = beta / se
    p_val = 2 * (1 - stats.t.cdf(np.abs(t_stat), df=G - 1))
    return beta, se, p_val, G


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    X = _reg.build_design(df, extra_cols=[])
    y = df["income_vulnerability"].values.astype(float)
    cluster = df["koy"].astype(str).values

    # HC1 point estimates (identical to Table 4a/4b) for reference
    beta_ols, se_ols_hc1, p_ols_hc1, _, _ = _reg.white_hc1_ols(X, y)
    beta_fl, se_fl_hc1, p_fl_hc1, _, _, _ = _reg.fractional_logit_qmle(X, y)

    beta_ols_cl, se_ols_cl, p_ols_cl, G = cluster_robust_ols(X, y, cluster)
    beta_fl_cl, se_fl_cl, p_fl_cl, _ = cluster_robust_fl(X, y, cluster)

    # sanity check: cluster-robust point estimates must equal the HC1 ones
    # (same beta; only the standard error changes)
    assert np.allclose(beta_ols, beta_ols_cl, atol=1e-8)
    assert np.allclose(beta_fl, beta_fl_cl, atol=1e-8)

    rows = []
    for var in TARGET_VARS:
        j = list(X.columns).index(var)
        rows.append({
            "variable": TARGET_LABELS[var], "model": "OLS",
            "beta": beta_ols[j],
            "se_hc1": se_ols_hc1[j], "p_hc1": p_ols_hc1[j],
            "se_village_clustered": se_ols_cl[j], "p_village_clustered": p_ols_cl[j],
        })
        rows.append({
            "variable": TARGET_LABELS[var], "model": "Fractional logit",
            "beta": beta_fl[j],
            "se_hc1": se_fl_hc1[j], "p_hc1": p_fl_hc1[j],
            "se_village_clustered": se_fl_cl[j], "p_village_clustered": p_fl_cl[j],
        })

    table = pd.DataFrame(rows)
    table.to_csv(f"{OUTPUT_DIR}/TableA2_village_clustered_se.csv", index=False)

    print(f"\n=== Table A2: village-clustered SEs (N farms=286, N villages={G}) ===")
    print(table.round(5).to_string(index=False))
    print(f"\nCheck vs manuscript: net liquidity FL p_hc1={p_fl_hc1[list(X.columns).index('net_liquidity_try_z')]:.3f} "
          f"(expected 0.046), p_village_clustered={p_fl_cl[list(X.columns).index('net_liquidity_try_z')]:.3f} "
          f"(expected ~0.043 -- robust to clustering)")
    print(f"Check vs manuscript: government support OLS p_hc1={p_ols_hc1[list(X.columns).index('gov_support_try_z')]:.3f} "
          f"(expected 0.037), p_village_clustered={p_ols_cl[list(X.columns).index('gov_support_try_z')]:.3f} "
          f"(expected ~0.051 -- loses significance under clustering, consistent with the cautious "
          f"interpretation of this control variable already given in the manuscript)")


if __name__ == "__main__":
    main()
