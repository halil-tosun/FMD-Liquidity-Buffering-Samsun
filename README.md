# Financial Liquidity as an Independent Buffer Against Foot-and-Mouth Disease–Related Income Vulnerability in Mixed-Species Smallholder Farms

## Reproducibility Package

This repository contains the complete reproducibility package accompanying
a manuscript that tests whether farm-household financial liquidity (cash
relative to debt) is associated with reduced FMD-attributable income
vulnerability independently of off-farm income diversification, using
survey data from 286 mixed-species smallholder farms in Samsun Province,
Turkiye, collected during the 2022-2023 production period that coincided
with a confirmed FMD incursion.

This package is intentionally organized around the *study* rather than
any single journal submission. If the manuscript title, framing, or
target journal changes during peer review, this repository and its
contents remain valid without modification.

---

## Repository Overview

This repository follows open science and computational reproducibility
principles and includes:

- Complete Python source code (dataset construction, descriptive
  statistics, OLS and fractional logit regression, decomposition and
  trimmed-sample robustness checks, VIF diagnostics, Oster (2019)
  confounding-sensitivity bounds, minimum-detectable-effect precision
  analysis, stratum-heterogeneity testing, and figure generation)
- The complete farm-level analytical dataset (N = 286 mixed-species
  smallholder farms, 2022-2023) and the original raw survey file
- Comprehensive documentation of data provenance, sampling design, and
  known data-quality handling
- Software environment specifications

---

## Repository Structure

```text
FMD-Liquidity-Buffering-Samsun/
├── code/
│   ├── _paths.py                            # shared path/config constants
│   ├── 01_build_dataset.py                  # builds analysis_dataset.csv
│   ├── 02_descriptive_and_correlation.py    # Tables 1, 2, 3
│   ├── 03_regression_models.py              # Tables 4a, 4b, 5a, 5b
│   ├── 04_decomposition_and_robustness.py   # Tables 6, 7
│   ├── 05_vif_diagnostics.py                # Table 8
│   ├── 06_sensitivity_confounding.py        # Table 9 (Oster 2019 bounding)
│   ├── 07_precision_and_heterogeneity.py    # Tables 10, 11, 11b
│   ├── 09_buffalo_subsample.py              # Table A1
│   ├── 10_village_clustered_robustness.py   # Table A2
│   ├── 08_figures.py                        # Figures 1-6, A1
│   └── run_all.py                           # runs the full pipeline in order
├── data/
│   ├── raw/
│   │   └── readme.txt                       # ANALI_Z.xlsx withheld (human-subjects data); contact corresponding author
│   └── processed/
│       ├── farm_level_data.csv               # canonical farm-level data (N=286)
│       └── analysis_dataset.csv              # generated; full analytical dataset
├── output/                                  # generated tables (.csv)
├── figures/                                 # generated figures (.png, 300 DPI)
├── docs/
│   ├── CODEBOOK.md
│   ├── DATA_DESCRIPTION.md
│   ├── REPRODUCIBILITY_CHECKLIST.md
│   └── Replication_Guide.md
├── README.md
├── CHANGELOG.md
├── CITATION.cff
├── .zenodo.json
├── LICENSE
├── requirements.txt
├── environment.yml
└── .gitignore
```

## Documentation

- **docs/CODEBOOK.md** -- analytical workflow and script-by-script description, including every derived variable
- **docs/DATA_DESCRIPTION.md** -- data provenance, sampling design, full variable dictionary, and known data-quality notes
- **docs/REPRODUCIBILITY_CHECKLIST.md** -- reproducibility checklist
- **docs/Replication_Guide.md** -- complete, step-by-step replication guide

**Before reusing this dataset, read `docs/DATA_DESCRIPTION.md` in full.**
This is original human-subjects survey data, not third-party public data;
the document covers data governance, the raw-sheet AVERAGE-formula
artefact row that must be excluded, the farm-ID alignment procedure
between the raw and processed files, and the currency-conversion
convention used throughout.

## Installation

```bash
conda env create -f environment.yml
conda activate fmd-liquidity-buffering-repro
```

or

```bash
pip install -r requirements.txt
```

## Run

```bash
cd code
python run_all.py
```

This reproduces the complete analytical workflow end to end: dataset
construction from the raw survey file; descriptive statistics and
bivariate correlations (Tables 1-3); the main-effects and interaction
regressions under both OLS and fractional logit (Tables 4-5); the
outcome-decomposition and trimmed-sample robustness checks (Tables 6-7);
VIF diagnostics (Table 8); the Oster (2019) coefficient-stability
bounding analysis (Table 9); the minimum-detectable-effect precision
analysis and stratum-heterogeneity test (Tables 10-11); and all seven
figures (six main-text figures plus Appendix Figure A1).

Every script prints one or more lines beginning `Check vs manuscript:`
that state the expected published value alongside the value just
computed, so successful reproduction can be verified from the console
output alone, without opening any file.

**Expected runtime:** under 10 seconds on a standard laptop.

## Script-to-Output Correspondence

| Script | Produces |
|---|---|
| `01_build_dataset.py` | `data/processed/analysis_dataset.csv` (used by every later step) |
| `02_descriptive_and_correlation.py` | Table 1, Table 1b (USD equivalents), Table 2, Table 3 |
| `03_regression_models.py` | Table 4a, Table 4b, Table 5a, Table 5b |
| `04_decomposition_and_robustness.py` | Table 6, Table 7 |
| `05_vif_diagnostics.py` | Table 8 |
| `06_sensitivity_confounding.py` | Table 9 (Oster 2019 coefficient-stability bounds) |
| `07_precision_and_heterogeneity.py` | Table 10 (minimum detectable effect), Table 11 (stratum heterogeneity), Table 11b (exact covariance-aware stratum total effects, used by Figure 6) |
| `09_buffalo_subsample.py` | Table A1 (buffalo-ownership sub-sample comparison) |
| `10_village_clustered_robustness.py` | Table A2 (village-clustered standard errors for the net-liquidity and government-support coefficients) |
| `08_figures.py` | Figures 1-6, A1 |

## A Note on Figure 5 and Figure 6: Exact vs. Approximate Standard Errors

Figure 5 (coefficient-stability plot) and Figure 6 (stratum-heterogeneity
forest plot) both display quantities derived from regression coefficients
reported in more than one table. Every value plotted is read directly
from the corresponding table's own CSV output (`08_figures.py` contains
no hard-coded coefficients or standard errors), and Figure 6 in
particular uses the **exact, covariance-aware standard error** for each
stratum's total effect (`Table11b_stratum_total_effects_exact_SE.csv`),
computed via the delta-method contrast `Var(c'\u03B2) = c'Vc` applied to the
full HC1 covariance matrix of the joint regression. A naive
`sqrt(SE1^2 + SE2^2)` combination of the main-effect and interaction-term
standard errors would ignore their covariance and overstate the true
standard error; see `docs/CODEBOOK.md` for the full derivation.

## Verification Status

Every script in this package was run and its console output compared
against the manuscript before this package was finalized. **All tables
(1 through 11b) reproduce exactly**, including the Oster (2019) bounding
parameters, the minimum-detectable-effect values, and the joint Wald test
for stratum heterogeneity. Full detail in `docs/CODEBOOK.md`.

## Citation

Please cite both the published article (once available) and this
archived repository. Citation metadata are provided in `CITATION.cff`
and `.zenodo.json`.

## License

MIT License (code in this repository). The underlying farm-level survey
dataset is original human-subjects research data governed separately;
see `docs/DATA_DESCRIPTION.md` for provenance, anonymization, and terms
of reuse, and `docs/REPRODUCIBILITY_CHECKLIST.md` for the ethics-approval
confirmation required before public deposition.

## Contact

**Halil Tosun**

Department of Animal Science, School of Agricultural and Food Sciences,
ADA University, Baku, Azerbaijan

ORCID: https://orcid.org/0000-0001-5117-0390

Email: halilibrahimtosun@gmail.com

**Hatice Turkten**

Department of Agricultural Economics, Faculty of Agriculture, Ondokuz
Mayis University, Samsun, Turkiye

ORCID: https://orcid.org/0000-0003-2037-7756

## DOI

**Zenodo DOI:** https://doi.org/xxxx *(placeholder -- to be updated upon deposition)*

The manuscript's own DOI (once published) will be added to this file and
to the citation metadata files at that time.

## Version

**Version:** 1.0.0
