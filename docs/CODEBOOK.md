# Codebook: Analytical Workflow

This document describes the complete analytical workflow, script by
script, and the regression variable list used throughout.

## Regression variable list (matches manuscript Materials and Methods)

Main-effects models (Tables 4a/4b) regress `income_vulnerability` on:
`net_liquidity_try_z`, `nonfarm_income_z`, `gov_support_try_z`,
`has_buffalo`, `total_herd_size_z`, `education_code_z`,
`farming_experience_years_z`, `household_size_z`, and stratum dummies
(`stratum_2`, `stratum_3`, reference = Stratum 1).

Interaction models (Tables 5a/5b) add `liquidity_x_offfarm_z`.

Heterogeneity model (Table 11) adds `liq_x_stratum2` and
`liq_x_stratum3` (net_liquidity_z x stratum dummies) to the main-effects
specification.

## Script-by-script description

### `01_build_dataset.py`
Loads `data/raw/ANALI_Z.xlsx` (cash, debt, government support only) and
`data/processed/farm_level_data.csv` (everything else), aligns them by
farm_id (with an automatic district/village cross-check), computes all
derived variables (see `docs/DATA_DESCRIPTION.md` Section 5.3), and
writes `data/processed/analysis_dataset.csv`.

### `02_descriptive_and_correlation.py`
Table 1 (descriptive statistics + USD equivalents), Table 2 (categorical
variables + subgroup comparison by buffalo ownership), Table 3 (pairwise
Pearson correlations among all seven continuous predictors, including
household size).

### `03_regression_models.py`
Implements two estimators used by every regression table in this
package:
- `white_hc1_ols(X, y)`: OLS with White (HC1) heteroskedasticity-robust
  standard errors (single observation per farm; no clustering needed).
- `fractional_logit_qmle(X, y)`: fractional logit (Papke and Wooldridge,
  1996) estimated by Bernoulli quasi-maximum likelihood via iteratively
  reweighted least squares (IRLS), with robust ("sandwich") variance and
  average marginal effects (AME).

Produces Table 4a (OLS main effects), Table 4b (fractional logit main
effects), Table 5a (OLS interaction), Table 5b (fractional logit
interaction), each with coefficients, robust SEs, 95% CIs, AME (where
applicable), and p-values.

### `04_decomposition_and_robustness.py`
Table 6: re-estimates the OLS main-effects model with the outcome
redefined to include only production losses, and separately only
treatment costs, to test whether the liquidity association is driven by
a mechanical treatment-cost accounting channel.

Table 7: re-estimates the main-effects models (OLS and fractional logit)
after trimming the upper and lower 2.5% of the net-liquidity distribution
(N=271), to assess robustness to extreme observations. Reports SE
alongside beta and p-value for every variable, so that downstream
figures (Figure 5) can read exact values rather than requiring
hard-coded duplication.

### `05_vif_diagnostics.py`
Table 8: variance inflation factors and tolerance for the Table 4a
design matrix.

### `06_sensitivity_confounding.py`
Table 9: Oster (2019) coefficient-stability bounding analysis. Computes
the bounding parameter delta under two R_max assumptions (1.3 x R_ddot,
the conventional default, and 1.0, a conservative upper bound), and the
bias-adjusted coefficient beta* under the assumption of proportional
selection on observables and unobservables (delta=1). See the inline
docstring for the full formula.

### `07_precision_and_heterogeneity.py`
Table 10: retrospective minimum-detectable-effect (MDE) analysis for the
liquidity x off-farm-income interaction, computed as
`MDE = SE x (z_0.975 + z_0.80)` (~2.802 x SE), for both the OLS and
fractional logit interaction models.

Table 11: heterogeneity of the net-liquidity effect by sampling stratum,
via `net_liquidity_z x stratum` interaction terms and a joint Wald test.

**Table 11b (supplementary, used only by Figure 6):** the exact,
covariance-aware total effect of net liquidity within each stratum
(`beta_liquidity + beta_liquidity_x_stratumK` for K in {2,3}), together
with its correctly-derived standard error.

**Why a dedicated exact-SE calculation is necessary.** The natural way to
summarize "the net-liquidity effect within Stratum 2" is the linear
combination `beta_liquidity + beta_liquidity_x_stratum2`. The variance of
a linear combination of two coefficients is:

```
Var(beta_liquidity + beta_liquidity_x_stratum2)
    = Var(beta_liquidity) + Var(beta_liquidity_x_stratum2)
      + 2 * Cov(beta_liquidity, beta_liquidity_x_stratum2)
```

A naive `sqrt(SE_liquidity^2 + SE_interaction^2)` combination implicitly
assumes the covariance term is zero. It is not: in this model,
`Cov(beta_liquidity, beta_liquidity_x_stratum2) = -1.09e-6` and
`Cov(beta_liquidity, beta_liquidity_x_stratum3) = -1.34e-6` (both
non-trivial relative to the variances involved). `07_precision_and_heterogeneity.py`
therefore computes the *exact* standard error via the delta-method
contrast `Var(c'beta) = c' V c`, where `V` is the full HC1 covariance
matrix of the joint regression and `c` is a 0/1 contrast vector selecting
the relevant coefficients. Concretely:

| Stratum | Naive SE (sqrt of sum of squares) | Exact SE (c'Vc) |
|---|---|---|
| Stratum 2 | 0.001945 | 0.001267 |
| Stratum 3 | 0.002802 | 0.002273 |

The exact SEs are smaller in both cases, because the relevant
covariances are negative. This correction was identified and applied
before this package was finalized (see `CHANGELOG.md`); Figure 6 uses
only the exact values.

### `09_buffalo_subsample.py`
Re-estimates the primary OLS and fractional logit models separately for
buffalo-owning (N=98) and non-buffalo (N=188) farms, producing
**Table A1**. This checks whether the primary net-liquidity association
is driven disproportionately by one livestock-composition sub-group;
the coefficient remains negative and similar in magnitude in both
sub-samples, though neither reaches conventional significance at the
reduced sample sizes.

### `10_village_clustered_robustness.py`
Produces **Table A2**. The survey sample is stratified and farms are
nested within villages (`koy`): 193 villages for 286 farms, with up to
15 farms sharing a village. The primary analyses (script 03) report
White (HC1) heteroskedasticity-robust standard errors, which assume
independence across observations. This script re-estimates the
identical point estimates (beta) for the two variables most central to
the manuscript's hypotheses and control-variable discussion -- net
liquidity and government support -- using cluster-robust (CR1) standard
errors clustered at the village level, and reports both side by side.
The net-liquidity association is robust to village clustering in both
specifications (fractional logit *p* moves from 0.046 to 0.044); the
government-support control variable's OLS-only significance is not
robust to clustering (*p* moves from 0.037 to 0.051), consistent with
the cautious, non-causal interpretation already given to that variable
in the manuscript (Section 4.4).

### `08_figures.py`
Generates all six main-text figures plus Appendix Figure A1. Every
numeric value plotted is read from the CSV outputs of scripts 01-07
(no hard-coded coefficients or standard errors anywhere in this
script), so that regenerating any upstream table automatically keeps
the figures consistent:

- **Figure 1** -- distribution of income vulnerability (`analysis_dataset.csv`)
- **Figure 2** -- conceptual model (static diagram; p-values in the
  annotation text are transcribed from Tables 4b/5b/7 and updated
  manually if those tables change)
- **Figure 3** -- fractional logit AME plot (`Table4b_FL_main.csv`)
- **Figure 4** -- net-liquidity distribution with trim bounds
  (`analysis_dataset.csv`, bounds recomputed directly via `.quantile()`)
- **Figure 5** -- coefficient-stability plot across six specifications
  (`Table4a`, `Table5a`, `Table6`, `Table7`, `Table9` CSVs)
- **Figure 6** -- stratum-heterogeneity forest plot
  (`Table11b_stratum_total_effects_exact_SE.csv`)
- **Figure A1** (appendix) -- buffalo/non-buffalo sub-sample forest plot
  (`TableA1_buffalo_subsample.csv`)

### `run_all.py`
Runs all eight scripts in order and prints a completion summary.
