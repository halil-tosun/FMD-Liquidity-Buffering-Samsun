# Replication Guide

This guide walks through reproducing every table and figure in the
accompanying manuscript, step by step.

## 1. Set Up the Environment

**Option A -- Conda (recommended)**

```bash
conda env create -f environment.yml
conda activate fmd-liquidity-buffering-repro
```

**Option B -- pip**

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run the Full Pipeline

```bash
cd code
python run_all.py
```

You should see console output for eight steps, each printing the
table(s)/statistics it produces, followed by a total runtime (well under
10 seconds on a standard laptop).

## 3. Verify the Outputs

After running, check that the following files exist:

```
output/Table1_descriptive_continuous.csv
output/Table1b_currency_USD_equivalents.csv
output/Table2_categorical.csv
output/Table2_continued_subgroup_by_buffalo.csv
output/Table3_correlation_matrix.csv
output/Table4a_OLS_main.csv
output/Table4b_FL_main.csv
output/Table5a_OLS_interaction.csv
output/Table5b_FL_interaction.csv
output/Table6_decomposition.csv
output/Table7_robustness_trimmed.csv
output/Table8_VIF.csv
output/Table9_oster_bounding.csv
output/Table10_MDE_precision.csv
output/Table11_heterogeneity_by_stratum.csv
output/Table11b_stratum_total_effects_exact_SE.csv
output/TableA1_buffalo_subsample.csv
output/TableA2_village_clustered_se.csv

figures/Figure1_vulnerability_distribution.png
figures/Figure2_conceptual_model.png
figures/Figure3_AME_coefficients.png
figures/Figure4_liquidity_distribution_trim.png
figures/Figure5_coefficient_stability.png
figures/Figure6_heterogeneity_forest.png
figures/FigureA1_buffalo_subsample.png
```

## 4. Cross-Check Against the Manuscript

Every script prints explicit `Check vs manuscript:` lines comparing its
key computed statistics against the values reported in the paper. After
running `run_all.py`, scroll through the console output (or redirect it
to a file, e.g. `python run_all.py > run_log.txt`) and confirm every such
line shows a match. As of the last verified run, **all tables (1 through
11b) reproduce exactly**, including:

- Income vulnerability mean (4.15%) and median (3.95%)
- The main-effects and interaction regression coefficients and p-values
  (Tables 4a/4b, 5a/5b)
- The decomposition and trimmed-sample robustness results (Tables 6-7)
- Maximum VIF (2.05, Table 8)
- The Oster (2019) bounding parameters (delta = 19.0 and 5.5, Table 9)
- The minimum-detectable-effect values (0.0031 and 0.084, Table 10)
- The joint Wald test for stratum heterogeneity (chi2 = 0.09, p = 0.956, Table 11)

If you find a larger discrepancy than described in
`docs/REPRODUCIBILITY_CHECKLIST.md`, please open an issue, including your
Python and package versions.

## 5. Regenerate a Single Table or Figure

Each numbered script can be run independently, for example:

```bash
cd code
python 06_sensitivity_confounding.py
```

This is useful if you only want to re-verify one specific result (e.g.,
the Oster bounding analysis) without rerunning the full pipeline. Scripts
02 onward assume `data/processed/analysis_dataset.csv` already exists
(run `01_build_dataset.py` first if it does not), and `08_figures.py`
assumes the relevant `output/Table*.csv` files already exist (run the
corresponding earlier script(s) first if they do not).

## 6. Understanding the Data

Before reusing or extending this dataset, read `docs/DATA_DESCRIPTION.md`
in full, particularly:

- Section 3, on the sampling stratum (`tabaka`) field.
- Section 4, on the raw-sheet AVERAGE-formula artefact row and the
  farm-ID alignment procedure.
- Section 5, the full column dictionary, including which fields are
  read from the raw spreadsheet versus the processed CSV.
- Section 7, on known data-quality notes, particularly the self-reported
  nature of the financial variables and the post-outbreak timing of the
  net-liquidity measurement.

## 7. Understanding Figure 5 and Figure 6

Both figures combine coefficients from more than one regression table.
`docs/CODEBOOK.md` explains, with a worked example, why Figure 6 requires
the *exact* covariance-aware standard error (computed in
`07_precision_and_heterogeneity.py` and stored in `Table11b_*.csv`)
rather than a naive `sqrt(SE1^2 + SE2^2)` combination, which would ignore
the (non-zero, negative) covariance between the main-effect and
interaction-term coefficients and overstate the true standard error.

## 8. Troubleshooting

- **`ModuleNotFoundError`**: confirm the environment from Step 1 is
  activated before running `run_all.py`.
- **`FileNotFoundError` when running a script individually**: run the
  scripts it depends on first (see Section 5 above), or simply run
  `run_all.py` once to generate every intermediate file.
- **Alignment check fails in `01_build_dataset.py`**: this means the raw
  spreadsheet (`data/raw/ANALI_Z.xlsx`) and the processed CSV
  (`data/processed/farm_level_data.csv`) no longer agree on
  district/village order for at least one farm. Do not trust downstream
  results until this is resolved; see `docs/DATA_DESCRIPTION.md`,
  Section 4.
- **Figures look different from the manuscript**: confirm your
  matplotlib version matches `requirements.txt`; minor rendering
  differences across matplotlib versions do not affect the reported
  statistics, only cosmetic details (marker size, font rendering).
