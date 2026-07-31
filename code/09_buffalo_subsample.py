# -*- coding: utf-8 -*-
"""
09_buffalo_subsample.py
---------------------------------------------------------------------------
Reproduces Appendix Table A1: the net-liquidity coefficient re-estimated
separately within buffalo-owning and non-buffalo-owning sub-samples.

Rationale: water buffalo ownership is itself a strong predictor of income
vulnerability (Table 4a/4b). This check addresses the concern that the
liquidity association might be an artefact confined to, or driven
primarily by, buffalo-owning farms, rather than a general buffering
mechanism across the study population.
---------------------------------------------------------------------------
"""

import pandas as pd
from importlib import import_module

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

reg = import_module("03_regression_models")


def run_subsample(sub, label):
    X = reg.build_design(sub, [])
    X = X.drop(columns=["has_buffalo"])  # constant within each sub-sample
    y = sub["income_vulnerability"].values.astype(float)

    beta_ols, se_ols, p_ols, r2_ols, n = reg.white_hc1_ols(X, y)
    beta_fl, se_fl, p_fl, ame_fl, pr2_fl, _ = reg.fractional_logit_qmle(X, y)

    idx = list(X.columns).index("net_liquidity_try_z")
    row = {
        "sub_sample": label, "n": n,
        "ols_beta": beta_ols[idx], "ols_se": se_ols[idx], "ols_p": p_ols[idx],
        "fl_beta_logit": beta_fl[idx], "fl_ame": ame_fl[idx], "fl_p": p_fl[idx],
    }
    print(f"{label}: N={n}  OLS beta={beta_ols[idx]:.6f} se={se_ols[idx]:.6f} p={p_ols[idx]:.4f}  |  "
          f"FL AME={ame_fl[idx]:.5f} p={p_fl[idx]:.4f}")
    return row


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)

    row_buf = run_subsample(df[df.has_buffalo == 1].copy(), "Buffalo-owning farms")
    row_non = run_subsample(df[df.has_buffalo == 0].copy(), "Non-buffalo farms")

    table = pd.DataFrame([row_buf, row_non])
    table.to_csv(f"{OUTPUT_DIR}/TableA1_buffalo_subsample.csv", index=False)

    print("\n=== Table A1: Net-liquidity coefficient by buffalo-ownership sub-sample ===")
    print(table.round(5).to_string(index=False))
    print(f"\nCheck vs manuscript: buffalo N=98 OLS p=0.757 (expected), non-buffalo N=188 OLS p=0.438 (expected)")


if __name__ == "__main__":
    main()
