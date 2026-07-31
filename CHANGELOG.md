# Changelog

All notable changes to this reproducibility package are documented in
this file.

## [1.0.0] - 2026-07-31

### Added
- Initial public reproducibility package accompanying the manuscript
  "Financial Liquidity as an Independent Buffer Against Foot-and-Mouth
  Disease-Related Income Vulnerability in Mixed-Species Smallholder
  Farms: Evidence from Samsun, Turkiye."
- Raw survey file (`data/raw/ANALI_Z.xlsx`) and canonical processed
  farm-level data (`data/processed/farm_level_data.csv`, N = 286 farms).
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
