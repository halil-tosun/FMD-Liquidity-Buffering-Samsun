# Changelog

All notable changes to this reproducibility package are documented in
this file.

## [1.1.0] - 2026-08-01

### Added
- `code/10_village_clustered_robustness.py`, producing **Table A2**:
  village-clustered (CR1) standard errors for the net-liquidity and
  government-support coefficients in the OLS and fractional logit
  main-effects models, alongside the original HC1 standard errors, as
  an additional inference-robustness check (the underlying survey is
  stratified and nested within 193 villages). Added to `run_all.py`.

### Changed
- `code/08_figures.py`: the appendix forest plot (buffalo-ownership
  sub-sample comparison) was mislabeled "Figure 7" in both its
  in-figure title and output filename; it is Appendix Figure A1
  (companion to Table A1) and has been renamed accordingly
  (`FigureA1_buffalo_subsample.png`).
- `code/01_build_dataset.py`, `code/run_all.py`: added a clear,
  actionable error (`RawDataUnavailable`) when the restricted raw
  survey file is absent, and `run_all.py` now skips that step
  gracefully and continues the pipeline using the already-included
  `analysis_dataset.csv`, instead of crashing.
- Corrected the claim in `docs/REPRODUCIBILITY_CHECKLIST.md` and the
  file-tree comment in `README.md` that `data/raw/ANALI_Z.xlsx` is
  included in this package. It is not: this is original human-subjects
  survey data and is withheld pending request to the corresponding
  author (`data/raw/readme.txt`). Only the de-identified processed
  data (`farm_level_data.csv`, `analysis_dataset.csv`) is shipped.
- Corrected 8 Tolerance values in Table 8 that had been computed as
  1/round(VIF, 2) rather than round(1/VIF, 5), causing small (~0.001)
  discrepancies from this package's output.
- Corrected the manuscript's reported uncontrolled *R̃*<sup>2</sup> in
  Table 9 / Section 3.8 text (0.008 -> 0.007; this package computes
  0.00749, which rounds to 0.007).
- Corrected ~40 confidence-interval bounds (and two p-values) in
  Tables 4a, 4b, 5a, and 5b that the manuscript had computed from
  already-rounded coefficients and standard errors (beta_rounded +/-
  1.96 x SE_rounded) rather than from full-precision values before
  rounding, causing last-digit rounding differences from this
  package's output.

## [1.0.0] - 2026-07-31

### Added
- Initial public reproducibility package accompanying the manuscript
  "Financial Liquidity as an Independent Buffer Against Foot-and-Mouth
  Disease-Related Income Vulnerability in Mixed-Species Smallholder
  Farms: Evidence from Samsun, Turkiye."
- Canonical processed farm-level data (`data/processed/farm_level_data.csv`,
  N = 286 farms) and the derived `analysis_dataset.csv`. The raw survey
  file (`data/raw/ANALI_Z.xlsx`) is original human-subjects data and is
  withheld from this package (see `data/raw/readme.txt`).
- Eight numbered analysis scripts (`code/01_*.py` - `code/08_*.py`)
  reproducing Tables 1-11b and Figures 1-6, plus `run_all.py`.
- Full documentation set (`docs/CODEBOOK.md`,
  `docs/DATA_DESCRIPTION.md`, `docs/REPRODUCIBILITY_CHECKLIST.md`,
  `docs/Replication_Guide.md`).

### Methodological notes
- Figure 6 (stratum-heterogeneity forest plot) uses exact,
  covariance-aware standard errors for each stratum's total effect
  (`Table11b_stratum_total_effects_exact_SE.csv`), computed via the
  delta-method contrast `Var(c'\u03B2) = c'Vc` on the full HC1 covariance
  matrix of the joint regression. An earlier internal draft of this
  figure used a `sqrt(SE1^2 + SE2^2)` approximation that ignores
  `Cov(\u03B2_liquidity, \u03B2_liquidity x stratumK)` and modestly overstated the
  standard errors; this was corrected before this package was finalized
  (see `docs/CODEBOOK.md` for the full derivation and a before/after
  comparison).

### Known Issues (see `docs/DATA_DESCRIPTION.md` for full detail)
- Cash, debt, and government-support figures are self-reported and were
  not independently verified.
- Net liquidity was measured at a single point in time (post-outbreak),
  so it cannot fully rule out reverse causality; the Oster (2019)
  bounding analysis (Table 9) partially addresses this in the absence of
  a valid instrument, but is not a substitute for one.
