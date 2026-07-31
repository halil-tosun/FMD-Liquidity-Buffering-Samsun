# -*- coding: utf-8 -*-
"""
run_all.py
---------------------------------------------------------------------------
Runs the complete analysis pipeline in order, reproducing every table
(1-11, including 4a/4b, 5a/5b, and the supplementary 11b) and every
figure (1-6) reported in the manuscript "Financial Liquidity as an
Independent Buffer Against Foot-and-Mouth Disease-Related Income
Vulnerability in Mixed-Species Smallholder Farms: Evidence from Samsun,
Turkiye".

Usage (from the repository root):
    cd code
    python run_all.py

Requires: Python 3.12, pandas, numpy, scipy, matplotlib, openpyxl.
Expected runtime: well under 30 seconds on a standard laptop.
---------------------------------------------------------------------------
"""

import importlib
import os
import sys
import time

from _paths import ANALYSIS_DATASET_CSV

STEPS = [
    "01_build_dataset",
    "02_descriptive_and_correlation",
    "03_regression_models",
    "04_decomposition_and_robustness",
    "05_vif_diagnostics",
    "06_sensitivity_confounding",
    "07_precision_and_heterogeneity",
    "09_buffalo_subsample",
    "10_village_clustered_robustness",
    "08_figures",
]


def main():
    t0 = time.time()
    for step in STEPS:
        print("\n" + "=" * 78)
        print(f"RUNNING: {step}.py")
        print("=" * 78)
        mod = importlib.import_module(step)
        try:
            mod.main()
        except getattr(mod, "RawDataUnavailable", ()) as exc:
            if not os.path.isfile(ANALYSIS_DATASET_CSV):
                # No fallback available either -- this is a real stop.
                raise
            print(str(exc))
            print("-> SKIPPING 01_build_dataset.py: data/processed/"
                  "analysis_dataset.csv is already present in this package, "
                  "so the pipeline continues from step 02 using it.")
    print("\n" + "=" * 78)
    print(f"PIPELINE COMPLETE in {time.time() - t0:.1f}s. "
          f"See output/ for all tables and figures/ for all figures.")
    print("=" * 78)


if __name__ == "__main__":
    sys.exit(main())
