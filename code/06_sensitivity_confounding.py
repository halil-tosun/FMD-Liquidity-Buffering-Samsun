# -*- coding: utf-8 -*-
"""
06_sensitivity_confounding.py
---------------------------------------------------------------------------
Reproduces Table 9: Oster (2019) coefficient-stability bounding analysis
for the net-liquidity effect on income vulnerability.

Rationale: the cross-sectional design does not support a valid
instrumental-variable strategy for net liquidity. As a partial substitute,
this script quantifies how much stronger selection on unobservables would
need to be, relative to selection on the observed covariates, to fully
explain away the estimated liquidity coefficient (Oster, 2019, JBES).
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd
from importlib import import_module

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

reg = import_module("03_regression_models")


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    y = df["income_vulnerability"].values.astype(float)

    # --- Uncontrolled (bivariate) regression: V_i ~ net_liquidity_z only ---
    X_unc = pd.DataFrame({"const": 1.0, "net_liquidity_try_z": df["net_liquidity_try_z"]})
    beta_unc, se_unc, p_unc, r2_unc, n_unc = reg.white_hc1_ols(X_unc, y)
    beta_tilde, R_tilde = beta_unc[1], r2_unc

    # --- Controlled (full) regression: Table 4a specification ---
    X_full = reg.build_design(df, [])
    beta_full, se_full, p_full, r2_full, n_full = reg.white_hc1_ols(X_full, y)
    liq_idx = list(X_full.columns).index("net_liquidity_try_z")
    beta_ddot, R_ddot = beta_full[liq_idx], r2_full

    results = []
    for label, Rmax in [("R_max = 1.3 x R_ddot (Oster default)", 1.3 * R_ddot),
                         ("R_max = 1.0 (conservative)", 1.0)]:
        delta = beta_ddot / ((beta_tilde - beta_ddot) * (Rmax - R_ddot) / (R_ddot - R_tilde))
        beta_star = beta_ddot - 1.0 * (beta_tilde - beta_ddot) * (Rmax - R_ddot) / (R_ddot - R_tilde)
        results.append({"Rmax_assumption": label, "Rmax": Rmax, "delta": delta, "beta_star_delta1": beta_star})

    table = pd.DataFrame({
        "quantity": ["Uncontrolled beta_tilde (bivariate)", "Uncontrolled R_tilde",
                     "Controlled beta_ddot (Table 4a)", "Controlled R_ddot",
                     f"delta (R_max=1.3xR_ddot={1.3*R_ddot:.3f})", "delta (R_max=1.0)",
                     "Bias-adjusted beta* (delta=1, R_max=1.3xR_ddot)",
                     "Bias-adjusted beta* (delta=1, R_max=1.0)"],
        "value": [beta_tilde, R_tilde, beta_ddot, R_ddot,
                  results[0]["delta"], results[1]["delta"],
                  results[0]["beta_star_delta1"], results[1]["beta_star_delta1"]],
    })
    table.to_csv(f"{OUTPUT_DIR}/Table9_oster_bounding.csv", index=False)

    print("\n=== Table 9: Oster (2019) coefficient-stability bounds ===")
    print(table.round(5).to_string(index=False))
    print(f"\nCheck vs manuscript: delta(1.3xR)={results[0]['delta']:.1f} (expected ~19.0), "
          f"delta(1.0)={results[1]['delta']:.1f} (expected ~5.5)")
    print(f"Check vs manuscript: beta*(delta=1, Rmax=1.3xR)={results[0]['beta_star_delta1']:.5f} (expected -0.00145)")
    print(f"Check vs manuscript: beta*(delta=1, Rmax=1.0)={results[1]['beta_star_delta1']:.5f} (expected -0.00125)")


if __name__ == "__main__":
    main()
