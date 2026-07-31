# -*- coding: utf-8 -*-
"""
02_descriptive_and_correlation.py
---------------------------------------------------------------------------
Reproduces:
  - Table 1  (descriptive statistics of continuous variables + USD equivalents)
  - Table 2  (categorical variables + subgroup comparison by buffalo ownership)
  - Table 3  (pairwise Pearson correlations among continuous predictors)
---------------------------------------------------------------------------
"""

import pandas as pd

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR, TRY_PER_USD


def table1(df):
    cols = ["income_vulnerability", "net_liquidity_try", "nonfarm_income", "gov_support_try",
            "total_herd_size", "education_code", "farming_experience_years", "household_size"]
    desc = df[cols].agg(["mean", "median", "std", "min", "max"]).T
    desc.index.name = "variable"
    desc = desc.reset_index()

    for col in ["net_liquidity_try", "nonfarm_income", "gov_support_try"]:
        for stat in ["mean", "median", "std", "min", "max"]:
            usd_col = f"{col}_{stat}_usd"
            row = desc[desc["variable"] == col]
            desc.loc[desc["variable"] == col, "usd_note"] = "see below"

    # Separate USD table for clarity (mirrors manuscript Table 1 note)
    usd_rows = []
    for col in ["net_liquidity_try", "nonfarm_income", "gov_support_try"]:
        for stat in ["mean", "median", "std", "min", "max"]:
            val = df[col].agg(stat)
            usd_rows.append({"variable": col, "stat": stat, "TRY": val, "USD": val / TRY_PER_USD})
    usd_df = pd.DataFrame(usd_rows)

    desc.to_csv(f"{OUTPUT_DIR}/Table1_descriptive_continuous.csv", index=False)
    usd_df.to_csv(f"{OUTPUT_DIR}/Table1b_currency_USD_equivalents.csv", index=False)

    print("\n=== Table 1: Descriptive statistics (continuous variables) ===")
    print(desc.round(4).to_string(index=False))
    print(f"\nCheck vs manuscript: income_vulnerability mean={df['income_vulnerability'].mean():.4f} "
          f"(expected 0.0415), median={df['income_vulnerability'].median():.4f} (expected 0.0395)")
    return desc


def table2(df):
    n = len(df)
    cat_rows = [
        {"variable": "Owns water buffalo", "n": int(df["has_buffalo"].sum()),
         "pct": 100 * df["has_buffalo"].mean()},
        {"variable": "Has off-farm income", "n": int(df["has_offfarm_income"].sum()),
         "pct": 100 * df["has_offfarm_income"].mean()},
        {"variable": "Stratum 1 (20-49 head)", "n": int((df["tabaka"] == 1).sum()),
         "pct": 100 * (df["tabaka"] == 1).mean()},
        {"variable": "Stratum 2 (50-384 head)", "n": int((df["tabaka"] == 2).sum()),
         "pct": 100 * (df["tabaka"] == 2).mean()},
        {"variable": "Stratum 3 (>=385 head)", "n": int((df["tabaka"] == 3).sum()),
         "pct": 100 * (df["tabaka"] == 3).mean()},
    ]
    cat_df = pd.DataFrame(cat_rows)
    cat_df.to_csv(f"{OUTPUT_DIR}/Table2_categorical.csv", index=False)

    sub_cols = ["income_vulnerability", "net_liquidity_try", "nonfarm_income",
                "gov_support_try", "total_herd_size"]
    sub = df.groupby("has_buffalo")[sub_cols].agg(["mean", "std"])
    sub.to_csv(f"{OUTPUT_DIR}/Table2_continued_subgroup_by_buffalo.csv")

    print("\n=== Table 2: Categorical variables ===")
    print(cat_df.round(1).to_string(index=False))
    print("\n=== Table 2 (continued): Subgroup comparison by buffalo ownership ===")
    print(sub.round(4).to_string())
    return cat_df, sub


def table3(df):
    corr_cols = ["net_liquidity_try", "nonfarm_income", "gov_support_try", "total_herd_size",
                 "education_code", "farming_experience_years", "household_size"]
    corr = df[corr_cols].corr()
    corr.to_csv(f"{OUTPUT_DIR}/Table3_correlation_matrix.csv")

    print("\n=== Table 3: Pairwise Pearson correlations ===")
    print(corr.round(3).to_string())
    print(f"\nCheck vs manuscript: gov_support vs herd_size r = {corr.loc['gov_support_try','total_herd_size']:.3f} "
          f"(expected 0.416)")
    return corr


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    table1(df)
    table2(df)
    table3(df)


if __name__ == "__main__":
    main()
