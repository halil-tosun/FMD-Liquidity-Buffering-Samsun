# -*- coding: utf-8 -*-
"""
07_precision_and_heterogeneity.py
---------------------------------------------------------------------------
Reproduces:
  - Table 10: Minimum detectable effect (MDE) for the liquidity x
    off-farm-income interaction (retrospective precision analysis, 80%
    power, two-sided alpha = 0.05).
  - Table 11: Heterogeneity of the net-liquidity effect by sampling
    stratum, via interaction terms (net_liquidity_z x stratum dummies)
    and a joint Wald test.

Also computes the exact, covariance-aware stratum-specific total effects
(beta_liquidity + beta_liquidity_x_stratumK) and their standard errors,
using the delta-method contrast Var(c'beta) = c' V c applied to the full
HC1 covariance matrix V of the joint regression. This is the correct
approach for Figure 6 (a naive sqrt(SE1^2 + SE2^2) combination would
ignore Cov(beta_liquidity, beta_liquidity_x_stratumK) and overstate the
standard error).
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd
from scipy import stats
from importlib import import_module

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

reg = import_module("03_regression_models")


def mde_table():
    """Table 10: retrospective minimum-detectable-effect analysis."""
    z_alpha = stats.norm.ppf(0.975)
    z_power = stats.norm.ppf(0.80)
    factor = z_alpha + z_power  # ~2.802

    rows = [
        {"specification": "OLS (Table 5a)", "se": 0.00109, "observed_beta": -0.00043},
        {"specification": "Fractional logit (Table 5b)", "se": 0.0300, "observed_beta": -0.0136},
    ]
    for r in rows:
        r["mde"] = r["se"] * factor
        r["mde_over_observed"] = abs(r["mde"] / r["observed_beta"])

    table = pd.DataFrame(rows)
    table.to_csv(f"{OUTPUT_DIR}/Table10_MDE_precision.csv", index=False)
    print("\n=== Table 10: Minimum detectable effect (MDE), 80% power, alpha=0.05 ===")
    print(table.round(5).to_string(index=False))
    print(f"\nCheck vs manuscript: MDE_OLS={table.loc[0,'mde']:.4f} (expected 0.0031), "
          f"MDE_FL={table.loc[1,'mde']:.3f} (expected 0.084)")
    return table


def heterogeneity_table_and_exact_ses():
    """Table 11 + exact covariance-aware per-stratum total-effect SEs
    (used by 08_figures.py for Figure 6)."""
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    tabaka_dummies = pd.get_dummies(df["tabaka"].astype(int), prefix="stratum", drop_first=True).astype(float)
    df["liq_x_stratum2"] = df["net_liquidity_try_z"] * tabaka_dummies["stratum_2"]
    df["liq_x_stratum3"] = df["net_liquidity_try_z"] * tabaka_dummies["stratum_3"]

    X = pd.concat([
        pd.Series(1.0, index=df.index, name="const"),
        df[["net_liquidity_try_z", "nonfarm_income_z", "gov_support_try_z", "has_buffalo",
            "total_herd_size_z", "education_code_z", "farming_experience_years_z", "household_size_z"]],
        tabaka_dummies,
        df[["liq_x_stratum2", "liq_x_stratum3"]],
    ], axis=1)
    y = df["income_vulnerability"].values.astype(float)

    Xm = X.values.astype(float)
    n, k = Xm.shape
    XtX_inv = np.linalg.pinv(Xm.T @ Xm)
    beta = XtX_inv @ Xm.T @ y
    resid = y - Xm @ beta
    meat = np.zeros((k, k))
    for i in range(n):
        xi = Xm[i:i + 1].T
        meat += (resid[i] ** 2) * (xi @ xi.T)
    V = (n / (n - k)) * XtX_inv @ meat @ XtX_inv  # full HC1 covariance matrix
    se = np.sqrt(np.diag(V))
    t_stat = beta / se
    p_val = 2 * (1 - stats.t.cdf(np.abs(t_stat), df=n - k))

    cols = list(X.columns)
    i_liq = cols.index("net_liquidity_try_z")
    i_s2 = cols.index("liq_x_stratum2")
    i_s3 = cols.index("liq_x_stratum3")

    # --- Table 11 (raw interaction-term coefficients, as reported in the manuscript) ---
    table11 = pd.DataFrame({
        "variable": ["Net liquidity (z), Stratum 1 (reference)",
                     "Net liquidity (z) x Stratum 2", "Net liquidity (z) x Stratum 3"],
        "beta": [beta[i_liq], beta[i_s2], beta[i_s3]],
        "se": [se[i_liq], se[i_s2], se[i_s3]],
        "p_value": [p_val[i_liq], p_val[i_s2], p_val[i_s3]],
    })
    table11.to_csv(f"{OUTPUT_DIR}/Table11_heterogeneity_by_stratum.csv", index=False)

    # Joint Wald test (H0: both interaction coefficients = 0)
    R = np.zeros((2, k)); R[0, i_s2] = 1; R[1, i_s3] = 1
    Wald = (R @ beta).T @ np.linalg.pinv(R @ V @ R.T) @ (R @ beta)
    from scipy.stats import chi2
    p_joint = 1 - chi2.cdf(Wald, df=2)

    print("\n=== Table 11: Heterogeneity of the net-liquidity effect by sampling stratum ===")
    print(table11.round(5).to_string(index=False))
    print(f"Joint Wald test (H0: both interactions=0): chi2={Wald:.3f}, p={p_joint:.4f}")
    print(f"Check vs manuscript: chi2=0.09 p=0.956 (expected)")

    # --- Exact, covariance-aware per-stratum TOTAL effect (for Figure 6) ---
    c1 = np.zeros(k); c1[i_liq] = 1
    c2 = np.zeros(k); c2[i_liq] = 1; c2[i_s2] = 1
    c3 = np.zeros(k); c3[i_liq] = 1; c3[i_s3] = 1

    stratum_effects = pd.DataFrame({
        "stratum": ["Stratum 1 (20-49 head, reference)", "Stratum 2 (50-384 head)", "Stratum 3 (\u2265385 head)"],
        "beta_total": [c1 @ beta, c2 @ beta, c3 @ beta],
        "se_exact": [np.sqrt(c1 @ V @ c1), np.sqrt(c2 @ V @ c2), np.sqrt(c3 @ V @ c3)],
    })
    stratum_effects.to_csv(f"{OUTPUT_DIR}/Table11b_stratum_total_effects_exact_SE.csv", index=False)

    print("\n=== Table 11b (supplementary): exact covariance-aware per-stratum total effect ===")
    print(stratum_effects.round(6).to_string(index=False))
    print("(Used for Figure 6; Cov(beta_liq, beta_liq_x_stratumK) is correctly propagated via the "
          "delta-method contrast Var(c'beta) = c'Vc, unlike a naive sqrt(SE1^2+SE2^2) combination.)")

    return table11, stratum_effects, (Wald, p_joint)


def main():
    mde_table()
    heterogeneity_table_and_exact_ses()


if __name__ == "__main__":
    main()
