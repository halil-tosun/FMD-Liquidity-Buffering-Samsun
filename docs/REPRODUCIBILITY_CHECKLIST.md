# Reproducibility Checklist

This checklist follows standard computational reproducibility practice
(cf. the ACM/NISO reproducibility badging criteria and common journal
reproducibility policies).

## Code

- [x] Complete analysis code provided (`code/`), covering every table and
      figure in the manuscript.
- [x] Code runs end-to-end via a single entry point (`code/run_all.py`).
- [x] Each numbered script can also be run independently to regenerate
      one specific table/figure (later scripts depend only on the CSV
      outputs of earlier scripts, not on in-memory state).
- [x] No hard-coded absolute file paths; all paths are relative and
      resolved via `code/_paths.py` regardless of the working directory
      the scripts are launched from.
- [x] No script contains hard-coded coefficients, standard errors, or
      p-values; every number reported in a table or plotted in a figure
      is computed from the data or read from another script's CSV
      output (see `docs/CODEBOOK.md`, Figure 5/6 note).
- [x] Software environment fully pinned (`requirements.txt`,
      `environment.yml`).
- [x] No randomization/resampling is used anywhere in this pipeline
      (all estimators are closed-form or deterministic IRLS), so no
      random seed is required for exact reproducibility.

## Data

- [x] The complete *processed* analytical dataset is included
      (`data/processed/farm_level_data.csv`, `data/processed/analysis_dataset.csv`;
      N=286 farms) -- sufficient to reproduce every manuscript table and
      figure (scripts 02-09).
- [ ] The *raw* survey file (`data/raw/ANALI_Z.xlsx`) is **not** included in
      this package. It contains original human-subjects data and is
      withheld pending request to the corresponding author (see
      `data/raw/readme.txt`). `code/01_build_dataset.py`, which builds
      `analysis_dataset.csv` from this raw file, is provided for
      provenance/methodology transparency only and cannot be run without
      it; `run_all.py` detects this and skips that step automatically.
- [x] Every column is documented (`docs/DATA_DESCRIPTION.md`).
- [x] Data provenance, sampling design, and known data-quality issues
      are documented in full, including the raw-sheet artefact row and
      the farm-ID alignment procedure (`docs/DATA_DESCRIPTION.md`,
      Sections 3-4 and 7).
- [ ] **Action required before public deposition:** confirm that ethics
      approval / informed consent covers public release of this
      anonymized, village-level-identified dataset. This box is
      intentionally left unchecked in this package; check it only after
      that confirmation has been obtained.

## Outputs

- [x] Running `run_all.py` regenerates all 11 manuscript tables (plus
      Tables 1b and 11b, the USD-equivalents supplement, Appendix Table
      A1, and Appendix Table A2) in `output/`.
- [x] Running `run_all.py` regenerates all seven figures (six main-text
      figures plus Appendix Figure A1) in `figures/` at 300 DPI.
- [x] A script-to-output correspondence table is provided
      (`docs/CODEBOOK.md`, `README.md`).

## Verification Performed

- [x] Every script was executed and its console output compared,
      table-by-table, against the corresponding manuscript table before
      this package was finalized. Each script prints explicit
      `Check vs manuscript:` lines for this purpose.
- [x] Tables 1 through 11b reproduce **exactly**, including the Oster
      (2019) bounding parameters (delta = 19.0 and 5.5), the
      minimum-detectable-effect values (0.0031 and 0.084), and the joint
      Wald test for stratum heterogeneity (chi2 = 0.09, p = 0.956).
- [x] All reported significance levels, effect directions, and
      model-comparison conclusions reproduce exactly.
- [x] Figure 6's standard errors were corrected from an earlier,
      covariance-naive approximation to the exact delta-method value
      before this package was finalized (see `CHANGELOG.md` and
      `docs/CODEBOOK.md`).

## Known Limitations of This Package

- Net liquidity is measured at a single point in time (post-outbreak);
  the Oster (2019) bounding analysis (Table 9) is a partial, non-causal
  robustness check for this, not a substitute for panel data or a valid
  instrument (see `docs/DATA_DESCRIPTION.md`, Section 7).
- Financial variables (cash, debt, government support) are self-reported
  and not independently verified.
