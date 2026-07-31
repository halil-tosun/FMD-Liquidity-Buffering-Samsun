# -*- coding: utf-8 -*-
"""
04_decomposition_and_robustness.py
---------------------------------------------------------------------------
Reproduces:
  - Table 6  (net liquidity coefficient under alternative decompositions of
              the loss measure: full V_i vs. production-losses-only vs.
              treatment-costs-only)
  - Table 7  (main-effects models re-estimated after trimming the upper and
              lower 2.5% of the net-liquidity distribution)
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR
from importlib import import_module

reg = import_module("03_regression_models")


def table6_decomposition(df):
    rows = []
    for outcome_col, outcome_label in [
        ("income_vulnerability", "V_i (full)"),
        ("V_production_only", "Production losses only (excl. treatment cost)"),
        ("V_treatment_only", "Treatment costs only"),
    ]:
        X = reg.build_design(df, [])
        y = df[outcome_col].values.astype(float)
        beta, se, p, r2, n = reg.white_hc1_ols(X, y)
        liq_idx = list(X.columns).index("net_liquidity_try_z")
        rows.append({
            "outcome": outcome_label,
            "mean_outcome": df[outcome_col].mean(),
            "liquidity_beta": beta[liq_idx],
            "se": se[liq_idx],
            "p_value": p[liq_idx],
            "r2": r2,
        })
    table = pd.DataFrame(rows)
    table.to_csv(f"{OUTPUT_DIR}/Table6_decomposition.csv", index=False)

    print("\n=== Table 6: Decomposition of the loss measure ===")
    print(table.round(5).to_string(index=False))

    treat_share = df["treatment_cost_try"].sum() / df["total_fmd_loss_try"].sum()
    print(f"\nTreatment-cost share of total loss (TRY sum basis) = {treat_share*100:.1f}% (expected 1.9%)")
    print(f"Check vs manuscript: production-only p={table.iloc[1]['p_value']:.3f} (expected 0.052), "
          f"treatment-only p={table.iloc[2]['p_value']:.3f} (expected 0.317)")
    return table


def table7_robustness(df):
    lo, hi = df["net_liquidity_try"].quantile([0.025, 0.975])
    df_trim = df[(df["net_liquidity_try"] >= lo) & (df["net_liquidity_try"] <= hi)].copy()

    # Re-standardize z-scores within the trimmed sample
    z_cols = ["net_liquidity_try", "nonfarm_income", "gov_support_try", "total_herd_size",
              "operator_age", "farming_experience_years", "household_size", "education_code"]
    for col in z_cols:
        df_trim[f"{col}_z"] = (df_trim[col] - df_trim[col].mean()) / df_trim[col].std()
    df_trim["liquidity_x_offfarm_z"] = df_trim["net_liquidity_try_z"] * df_trim["nonfarm_income_z"]

    rows = []
    for label, model_fn, coef_key in [
        ("OLS", reg.white_hc1_ols, None),
        ("FL", reg.fractional_logit_qmle, None),
    ]:
        X = reg.build_design(df_trim, [])
        y = df_trim["income_vulnerability"].values.astype(float)
        if label == "OLS":
            beta, se, p, r2, n = model_fn(X, y)
            fit = r2
        else:
            beta, se, p, ame, fit, n = model_fn(X, y)
        for var in ["net_liquidity_try_z", "nonfarm_income_z", "gov_support_try_z", "has_buffalo"]:
            idx = list(X.columns).index(var)
            rows.append({"model": label, "variable": reg.LABELS[var],
                         "beta": beta[idx], "se": se[idx], "p_value": p[idx], "fit_stat": fit, "n": n})

    table = pd.DataFrame(rows)
    table.to_csv(f"{OUTPUT_DIR}/Table7_robustness_trimmed.csv", index=False)

    print(f"\n=== Table 7: Robustness to extreme values (trimmed N={len(df_trim)}) ===")
    print(table.round(4).to_string(index=False))

    liq_ols_p = table[(table.model == "OLS") & (table.variable == "Net liquidity (z)")]["p_value"].iloc[0]
    liq_fl_p = table[(table.model == "FL") & (table.variable == "Net liquidity (z)")]["p_value"].iloc[0]
    print(f"\nCheck vs manuscript: N_trimmed={len(df_trim)} (expected 271), "
          f"liquidity OLS p={liq_ols_p:.3f} (expected 0.014), FL p={liq_fl_p:.3f} (expected 0.008)")
    return table


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    table6_decomposition(df)
    table7_robustness(df)


if __name__ == "__main__":
    main()
