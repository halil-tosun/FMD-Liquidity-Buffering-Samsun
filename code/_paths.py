# -*- coding: utf-8 -*-
"""
_paths.py
---------------------------------------------------------------------------
Shared paths and constants used by every script in this pipeline. All
paths are resolved relative to the repository root, so scripts run
correctly regardless of the working directory they are launched from.
---------------------------------------------------------------------------
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_XLSX_PATH = os.path.join(ROOT, "data", "raw", "ANALI_Z.xlsx")
RAW_SHEET = "TAMAMI"
FARM_LEVEL_CSV = os.path.join(ROOT, "data", "processed", "farm_level_data.csv")
ANALYSIS_DATASET_CSV = os.path.join(ROOT, "data", "processed", "analysis_dataset.csv")

OUTPUT_DIR = os.path.join(ROOT, "output")
FIGURES_DIR = os.path.join(ROOT, "figures")

TRY_PER_USD = 18.94  # average TCMB indicative exchange rate for the survey period

N_VALID_FARMS = 286  # genuine farm records in the raw sheet (see docs/DATA_DESCRIPTION.md
                      # for the trailing AVERAGE-formula artefact row this excludes)

SPECIES_KEY = {"cattle": "sigir", "buffalo": "manda", "sheep": "koyun", "goat": "keci"}

# Raw-sheet column indices (0-indexed), TAMAMI sheet
DISTRICT_COL = 3
VILLAGE_COL = 4
STRATUM_COL = 5
CASH_TOTAL_COL = 477       # nakit para (own + bank)
DEBT_TOTAL_COL = 482       # borc (personal+bank+firm+cooperative total)
SUPPORT_TOTAL_COL = 487    # toplam destek (TL)

RANDOM_SEED = 42  # used only by any bootstrap/resampling diagnostics

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)
