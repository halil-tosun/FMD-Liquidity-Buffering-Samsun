# -*- coding: utf-8 -*-
"""
01_build_dataset.py
---------------------------------------------------------------------------
Builds the single analysis dataset (data/processed/analysis_dataset.csv)
used by every subsequent script in this pipeline.

Two data sources are combined:
  (A) data/raw/ANALI_Z.xlsx (sheet "TAMAMI") - the original farm survey.
      Only three raw financial fields are read from here (total cash,
      total debt, total government support), because these fields are not
      present in the processed file (B) below.
  (B) data/processed/farm_level_data.csv - canonical, cleaned farm-level
      survey data (one row per farm, N = 286): herd composition, disease
      occurrence and losses by species, crop/livestock income, and
      household demographics (education, farming experience, household
      size, off-farm income). This file derives from the 2022-2023
      Samsun Province farm survey described in the manuscript's
      Materials and Methods section.

IMPORTANT DATA NOTE (see docs/DATA_DESCRIPTION.md for full detail):
  The raw XLSX sheet contains one trailing row that is a spreadsheet
  AVERAGE-formula artefact (non-integer herd counts, "#DIV/0!" fields), not
  a real farm. This script drops that row and aligns the remaining 286 raw
  rows to farm_id 1..286 by row position, which has been verified to match
  the district/village/stratum sequence in farm_level_data.csv exactly.

Output columns include (non-exhaustive): farm_id, ilce, koy, tabaka,
species herd counts, total_herd_size, has_buffalo, total_farm_income_try,
cash_total_try, debt_total_try, net_liquidity_try, nonfarm_income,
has_offfarm_income, gov_support_try, income_vulnerability (V_i),
V_production_only, V_treatment_only, education_code, farming_experience_years,
household_size, operator_age, and z-scored versions of the continuous
predictors used in the regression models.
---------------------------------------------------------------------------
"""

import os
import openpyxl
import pandas as pd

from _paths import (RAW_XLSX_PATH, RAW_SHEET, FARM_LEVEL_CSV, ANALYSIS_DATASET_CSV,
                     N_VALID_FARMS, SPECIES_KEY, DISTRICT_COL, VILLAGE_COL, STRATUM_COL,
                     CASH_TOTAL_COL, DEBT_TOTAL_COL, SUPPORT_TOTAL_COL)


class RawDataUnavailable(RuntimeError):
    """Raised when data/raw/ANALI_Z.xlsx is not present in this checkout.

    This is expected for the public package: the raw survey file contains
    original human-subjects data and is withheld pending request to the
    corresponding author (see data/raw/readme.txt and
    docs/DATA_DESCRIPTION.md, Section 2). It is NOT a bug. The fully
    processed data/processed/analysis_dataset.csv is already provided, so
    scripts 02-09 do not need this file and reproduce every manuscript
    table and figure without it.
    """
    pass


def safe_num(x):
    if x is None:
        return 0.0
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def load_raw_financials():
    """Reads cash, debt, and government-support totals from the raw TAMAMI
    sheet, dropping the trailing AVERAGE-formula artefact row and assigning
    farm_id 1..N_VALID_FARMS by row position."""
    if not os.path.isfile(RAW_XLSX_PATH):
        raise RawDataUnavailable(
            "\n\ndata/raw/ANALI_Z.xlsx is not present in this checkout.\n"
            "This is expected: the raw survey file contains original "
            "human-subjects data and is withheld from public release; see "
            "data/raw/readme.txt for how to request access from the "
            "corresponding author.\n"
            "This script (01_build_dataset.py) is provided for provenance/"
            "methodology transparency only -- it documents exactly how "
            "data/processed/analysis_dataset.csv was built. That file is "
            "already included in this package, so every downstream script "
            "(02-09) and every manuscript table/figure reproduces without "
            "needing the raw file. Run 'python run_all.py' and this step "
            "will be skipped automatically with a notice."
        )
    wb = openpyxl.load_workbook(RAW_XLSX_PATH, read_only=True, data_only=True)
    ws = wb[RAW_SHEET]

    raw_records = [row for row in ws.iter_rows(min_row=2, values_only=True) if row[2] is not None]

    if len(raw_records) != N_VALID_FARMS + 1:
        print(f"WARNING: expected {N_VALID_FARMS + 1} raw rows (286 farms + 1 "
              f"AVERAGE-artefact row), found {len(raw_records)}. Please check "
              f"data/raw/ANALI_Z.xlsx manually.")

    raw_records = raw_records[:N_VALID_FARMS]  # drop trailing artefact row

    recs = []
    for i, row in enumerate(raw_records):
        recs.append({
            "farm_id": i + 1,
            "raw_district": row[DISTRICT_COL],
            "raw_village": row[VILLAGE_COL],
            "cash_total_try": safe_num(row[CASH_TOTAL_COL]),
            "debt_total_try": safe_num(row[DEBT_TOTAL_COL]),
            "gov_support_try": safe_num(row[SUPPORT_TOTAL_COL]),
        })
    return pd.DataFrame(recs)


def build_dataset():
    fin = load_raw_financials()
    farm = pd.read_csv(FARM_LEVEL_CSV)

    # Alignment safety check: district/village must match between the two
    # sources for every farm_id (verified once during development; re-checked
    # here on every run).
    chk = farm[["farm_id", "ilce", "koy"]].merge(
        fin[["farm_id", "raw_district", "raw_village"]], on="farm_id", how="inner")
    bad = chk[(chk["ilce"] != chk["raw_district"]) | (chk["koy"] != chk["raw_village"])]
    if len(bad) > 0:
        raise RuntimeError(
            f"Alignment check FAILED for {len(bad)} farm(s): district/village do not "
            f"match between data/raw/ANALI_Z.xlsx and data/processed/farm_level_data.csv. "
            f"Do not trust downstream results until this is resolved."
        )
    print(f"Alignment check passed: all {len(chk)} farms match on district/village.")

    df = farm.merge(fin.drop(columns=["raw_district", "raw_village"]), on="farm_id", how="left")

    # --- Core derived variables ---
    df["total_farm_income_try"] = df["crop_income"] + df["livestock_income"]
    df["net_liquidity_try"] = df["cash_total_try"] - df["debt_total_try"]
    df["has_buffalo"] = (df["manda_sayi"] > 0).astype(int)
    df["has_offfarm_income"] = (df["nonfarm_income"] > 0).astype(int)
    df["total_herd_size"] = df[["sigir_sayi", "manda_sayi", "koyun_sayi", "keci_sayi"]].sum(axis=1)

    # --- Loss decomposition (production loss vs. treatment cost) per species ---
    prod_loss = pd.Series(0.0, index=df.index)
    treat_cost = pd.Series(0.0, index=df.index)
    for skey in SPECIES_KEY.values():
        has_disease = df[f"{skey}_hastalanan"] > 0
        milk_loss = (df[f"{skey}_sut_geliri"] - df[f"{skey}_hasta_sut_geliri"]).where(has_disease, 0).fillna(0)
        meat_loss = (df[f"{skey}_et_geliri"] - df[f"{skey}_hasta_et_geliri"]).where(has_disease, 0).fillna(0)
        extra = df[f"{skey}_ilave_masraf"].where(has_disease, 0).fillna(0)
        prod_loss += (milk_loss + meat_loss)
        treat_cost += extra

    df = df[df["total_farm_income_try"] > 0].copy()
    prod_loss = prod_loss.loc[df.index]
    treat_cost = treat_cost.loc[df.index]

    df["total_fmd_loss_try"] = prod_loss + treat_cost
    df["production_loss_try"] = prod_loss
    df["treatment_cost_try"] = treat_cost
    df["income_vulnerability"] = df["total_fmd_loss_try"] / df["total_farm_income_try"]
    df["V_production_only"] = prod_loss / df["total_farm_income_try"]
    df["V_treatment_only"] = treat_cost / df["total_farm_income_try"]

    # --- Standardized (z-scored) predictors, used in all regression models ---
    z_cols = ["net_liquidity_try", "nonfarm_income", "gov_support_try", "total_herd_size",
              "operator_age", "farming_experience_years", "household_size", "education_code"]
    for col in z_cols:
        df[f"{col}_z"] = (df[col] - df[col].mean()) / df[col].std()

    df["liquidity_x_offfarm_z"] = df["net_liquidity_try_z"] * df["nonfarm_income_z"]

    df.to_csv(ANALYSIS_DATASET_CSV, index=False, encoding="utf-8-sig")
    print(f"Analysis dataset written: {ANALYSIS_DATASET_CSV}")
    print(f"N farms = {len(df)}")
    print(f"Mean income vulnerability = {df['income_vulnerability'].mean():.4f} "
          f"(manuscript Table 1: 0.0415)")
    return df


def main():
    return build_dataset()


if __name__ == "__main__":
    main()
