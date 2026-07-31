# -*- coding: utf-8 -*-
"""
03_regression_models.py
---------------------------------------------------------------------------
Reproduces:
  - Table 4a  (main-effects model, OLS)
  - Table 4b  (main-effects model, fractional logit)
  - Table 5a  (interaction model, OLS)
  - Table 5b  (interaction model, fractional logit)

Methodology: White (HC1) heteroskedasticity-robust OLS, and fractional
logit (Papke & Wooldridge, 1996) estimated by Bernoulli QMLE via IRLS with
robust sandwich variance, exactly as described in the manuscript's
Materials and Methods.
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd
from scipy import stats

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

REFERENCE_SPECIES = None  # not applicable here (species is not a predictor in this model)

BASE_COLS = ["net_liquidity_try_z", "nonfarm_income_z", "gov_support_try_z", "has_buffalo",
             "total_herd_size_z", "education_code_z", "farming_experience_years_z", "household_size_z"]

LABELS = {
    "const": "Intercept",
    "net_liquidity_try_z": "Net liquidity (z)",
    "nonfarm_income_z": "Off-farm income (z)",
    "gov_support_try_z": "Government support (z)",
    "has_buffalo": "Water buffalo ownership (0/1)",
    "total_herd_size_z": "Total herd size (z)",
    "education_code_z": "Education (z)",
    "farming_experience_years_z": "Farming experience (z)",
    "household_size_z": "Household size (z)",
    "liquidity_x_offfarm_z": "Liquidity x Off-farm income (z)",
    "stratum_2": "Stratum 2 (ref.: Stratum 1)",
    "stratum_3": "Stratum 3 (ref.: Stratum 1)",
}


def build_design(df, extra_cols=None):
    tabaka_dummies = pd.get_dummies(df["tabaka"].astype(int), prefix="stratum", drop_first=True).astype(float)
    cols = BASE_COLS + (extra_cols or [])
    X = pd.concat([
        pd.Series(1.0, index=df.index, name="const"),
        df[cols],
        tabaka_dummies,
    ], axis=1)
    return X


def white_hc1_ols(X, y):
    Xm = X.values.astype(float)
    n, k = Xm.shape
    XtX_inv = np.linalg.pinv(Xm.T @ Xm)
    beta = XtX_inv @ Xm.T @ y
    resid = y - Xm @ beta
    meat = np.zeros((k, k))
    for i in range(n):
        xi = Xm[i:i + 1].T
        meat += (resid[i] ** 2) * (xi @ xi.T)
    V = (n / (n - k)) * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))
    t_stat = beta / se
    p_val = 2 * (1 - stats.t.cdf(np.abs(t_stat), df=n - k))
    r2 = 1 - np.sum(resid ** 2) / np.sum((y - y.mean()) ** 2)
    return beta, se, p_val, r2, n


def fractional_logit_qmle(X, y, max_iter=100, tol=1e-10):
    Xm = X.values.astype(float)
    n, k = Xm.shape
    beta = np.zeros(k)
    for _ in range(max_iter):
        eta = np.clip(Xm @ beta, -30, 30)
        mu = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), 1e-8, None)
        z = eta + (y - mu) / w
        WX = Xm * w[:, None]
        beta_new = np.linalg.pinv(Xm.T @ WX) @ (Xm.T @ (w * z))
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            break
        beta = beta_new

    eta = np.clip(Xm @ beta, -30, 30)
    mu = 1.0 / (1.0 + np.exp(-eta))
    w = np.clip(mu * (1 - mu), 1e-8, None)
    WX = Xm * w[:, None]
    bread = np.linalg.pinv(Xm.T @ WX)
    resid = y - mu
    meat = Xm.T @ (Xm * (resid ** 2)[:, None])
    V = bread @ meat @ bread
    se = np.sqrt(np.diag(V))
    t_stat = beta / se
    p_val = 2 * (1 - stats.t.cdf(np.abs(t_stat), df=n - k))
    ame = beta * w.mean()
    pseudo_r2 = np.corrcoef(mu, y)[0, 1] ** 2
    return beta, se, p_val, ame, pseudo_r2, n


def report_ols(df, extra_cols, label, fname):
    X = build_design(df, extra_cols)
    y = df["income_vulnerability"].values.astype(float)
    beta, se, p, r2, n = white_hc1_ols(X, y)
    ci_lo, ci_hi = beta - 1.96 * se, beta + 1.96 * se
    table = pd.DataFrame({
        "variable": [LABELS.get(c, c) for c in X.columns],
        "beta": beta, "se": se, "ci_low": ci_lo, "ci_high": ci_hi, "p_value": p,
    })
    table.to_csv(f"{OUTPUT_DIR}/{fname}.csv", index=False)
    print(f"\n=== {label} (OLS, N={n}, R2={r2:.3f}) ===")
    print(table.round(5).to_string(index=False))
    return table, r2


def report_fl(df, extra_cols, label, fname):
    X = build_design(df, extra_cols)
    y = df["income_vulnerability"].values.astype(float)
    beta, se, p, ame, pr2, n = fractional_logit_qmle(X, y)
    ci_lo, ci_hi = beta - 1.96 * se, beta + 1.96 * se
    table = pd.DataFrame({
        "variable": [LABELS.get(c, c) for c in X.columns],
        "beta_logit": beta, "se": se, "ci_low": ci_lo, "ci_high": ci_hi,
        "ame": ame, "p_value": p,
    })
    table.to_csv(f"{OUTPUT_DIR}/{fname}.csv", index=False)
    print(f"\n=== {label} (Fractional logit, N={n}, pseudo-R2={pr2:.3f}) ===")
    print(table.round(4).to_string(index=False))
    return table, pr2


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)

    t4a, r2_4a = report_ols(df, [], "Table 4a - Main effects", "Table4a_OLS_main")
    t4b, pr2_4b = report_fl(df, [], "Table 4b - Main effects", "Table4b_FL_main")

    t5a, r2_5a = report_ols(df, ["liquidity_x_offfarm_z"], "Table 5a - Interaction", "Table5a_OLS_interaction")
    t5b, pr2_5b = report_fl(df, ["liquidity_x_offfarm_z"], "Table 5b - Interaction", "Table5b_FL_interaction")

    print("\n--- Model fit summary (check vs manuscript) ---")
    print(f"Table 4a OLS R2 = {r2_4a:.3f} (expected 0.489)")
    print(f"Table 4b FL  pseudo-R2 = {pr2_4b:.3f} (expected 0.476)")
    print(f"Table 5a OLS R2 = {r2_5a:.3f} (expected 0.490)")
    print(f"Table 5b FL  pseudo-R2 = {pr2_5b:.3f} (expected 0.477)")

    liq_row = t4b[t4b["variable"] == "Net liquidity (z)"].iloc[0]
    print(f"\nNet liquidity (Table 4b): beta={liq_row['beta_logit']:.4f} "
          f"p={liq_row['p_value']:.3f} (expected beta=-0.0403, p=0.046)")

    inter_row_ols = t5a[t5a["variable"] == "Liquidity x Off-farm income (z)"].iloc[0]
    inter_row_fl = t5b[t5b["variable"] == "Liquidity x Off-farm income (z)"].iloc[0]
    print(f"Interaction (Table 5a OLS): p={inter_row_ols['p_value']:.3f} (expected 0.694)")
    print(f"Interaction (Table 5b FL):  p={inter_row_fl['p_value']:.3f} (expected 0.650)")


if __name__ == "__main__":
    main()
