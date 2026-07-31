# -*- coding: utf-8 -*-
"""
05_vif_diagnostics.py
---------------------------------------------------------------------------
Reproduces Table 8 (variance inflation factors and tolerance for the
Table 4a / Model 1 design matrix).
---------------------------------------------------------------------------
"""

import numpy as np
import pandas as pd
from importlib import import_module

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR

reg = import_module("03_regression_models")


def compute_vif(X):
    vifs = {}
    cols = [c for c in X.columns if c != "const"]
    for col in cols:
        y_ = X[col].values
        Xo = X.drop(columns=[col, "const"]).values
        Xo1 = np.column_stack([np.ones(len(Xo)), Xo])
        beta, *_ = np.linalg.lstsq(Xo1, y_, rcond=None)
        pred = Xo1 @ beta
        ss_res = np.sum((y_ - pred) ** 2)
        ss_tot = np.sum((y_ - y_.mean()) ** 2)
        r2 = 1 - ss_res / ss_tot
        vifs[col] = 1 / (1 - r2) if r2 < 0.9999 else np.inf
    return vifs


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    X = reg.build_design(df, [])
    vif = compute_vif(X)

    table = pd.DataFrame({
        "variable": [reg.LABELS.get(k, k) for k in vif.keys()],
        "vif": list(vif.values()),
    })
    table["tolerance"] = 1 / table["vif"]
    table.to_csv(f"{OUTPUT_DIR}/Table8_VIF.csv", index=False)

    print("\n=== Table 8: Variance inflation factors and tolerance ===")
    print(table.round(3).to_string(index=False))
    print(f"\nCheck vs manuscript: max VIF = {table['vif'].max():.2f} (expected < 2.1, gov. support = 2.05)")


if __name__ == "__main__":
    main()
