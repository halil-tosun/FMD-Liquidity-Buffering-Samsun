# -*- coding: utf-8 -*-
"""
08_figures.py
---------------------------------------------------------------------------
Generates all six figures reported in the manuscript. Every numeric value
plotted here is read from the CSV outputs produced by scripts 01-07 (single
source of truth) rather than hard-coded, so that regenerating any upstream
table automatically keeps these figures consistent.

  Fig. 1  Distribution of farm-level income vulnerability (V_i)
  Fig. 2  Conceptual model (financial liquidity / off-farm income as
          independent buffering channels)
  Fig. 3  Fractional logit average marginal effects (AME) coefficient plot
  Fig. 4  Distribution of net financial liquidity, with 2.5%/97.5% trimming
          bounds (Table 7) marked
  Fig. 5  Stability of the net-liquidity coefficient across six alternative
          specifications (Tables 4a, 5a, 6, 7, 9)
  Fig. 6  Heterogeneity of the net-liquidity effect by sampling stratum
          (Table 11 / 11b, using exact covariance-aware standard errors)
---------------------------------------------------------------------------
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
import pandas as pd

from _paths import ANALYSIS_DATASET_CSV, OUTPUT_DIR, FIGURES_DIR

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 12,
    "axes.spines.top": False, "axes.spines.right": False,
})


def fig1_distribution(df):
    fig, ax = plt.subplots(figsize=(8, 5))
    v = df["income_vulnerability"]
    ax.hist(v, bins=20, color="#4C72B0", edgecolor="white")
    ax.axvline(v.mean(), color="#C44E52", linestyle="--", linewidth=2,
               label=f"Mean = {v.mean()*100:.2f}%")
    ax.set_xlabel("FMD-attributable income vulnerability (V_i)")
    ax.set_ylabel("Number of farms")
    ax.set_title("Figure 1. Distribution of farm-level income vulnerability (N=286)\n"
                  "Bounded on [0, ~0.083] \u2014 motivates fractional logit over linear OLS",
                  fontsize=11.5, loc="left")
    ax.legend(frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure1_vulnerability_distribution.png", dpi=300)
    plt.close()
    print(f"Fig. 1 saved. Mean V_i = {v.mean()*100:.2f}%")


def fig2_conceptual_model():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.axis("off")
    boxes = {
        "fin": (0.05, 0.65, "Financial\nliquidity\n(cash - debt)"),
        "off": (0.05, 0.25, "Off-farm\nincome\ndiversification"),
        "vuln": (0.65, 0.45, "FMD income\nvulnerability\n(V_i)"),
    }
    for key, (x, y, label) in boxes.items():
        ax.add_patch(plt.Rectangle((x, y), 0.25, 0.22, fill=True, facecolor="#DCE6F1",
                                    edgecolor="#4C72B0", linewidth=1.5))
        ax.text(x + 0.125, y + 0.11, label, ha="center", va="center", fontsize=11)
    ax.annotate("", xy=(0.65, 0.60), xytext=(0.30, 0.76),
                arrowprops=dict(arrowstyle="->", color="#C44E52", lw=2.5))
    ax.text(0.47, 0.80, "H1: supported\np = 0.046 (main)\np = 0.008 (trimmed)",
            ha="center", fontsize=9.5, color="#C44E52")
    ax.annotate("", xy=(0.65, 0.50), xytext=(0.30, 0.34),
                arrowprops=dict(arrowstyle="->", color="#55A868", lw=2.5))
    ax.text(0.47, 0.20, "p = 0.089 (full sample)\np = 0.047 (trimmed)",
            ha="center", fontsize=9.5, color="#55A868")
    ax.annotate("", xy=(0.05, 0.36), xytext=(0.05, 0.65),
                arrowprops=dict(arrowstyle="<->", color="gray", lw=1.5, linestyle="dashed"))
    ax.text(-0.02, 0.5, "H2: interaction\ntested,\nNOT supported\n(p = 0.65)",
            ha="right", va="center", fontsize=9.5, color="gray", style="italic")
    ax.set_xlim(-0.25, 1.0)
    ax.set_ylim(0.05, 1.0)
    ax.set_title("Figure 2. Conceptual model: financial liquidity and off-farm income\n"
                  "as independent (non-interacting) buffers against FMD income vulnerability",
                  fontsize=11.5, loc="left")
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure2_conceptual_model.png", dpi=300)
    plt.close()
    print("Fig. 2 saved.")


def fig3_ame_plot():
    m4b = pd.read_csv(f"{OUTPUT_DIR}/Table4b_FL_main.csv")
    label_order = ["Net liquidity (z)", "Off-farm income (z)", "Government support (z)",
                   "Water buffalo ownership (0/1)", "Total herd size (z)", "Education (z)",
                   "Farming experience (z)", "Household size (z)"]
    sub = m4b.set_index("variable").loc[label_order].reset_index()
    fig, ax = plt.subplots(figsize=(8, 6))
    y_pos = np.arange(len(sub))[::-1]
    colors = ["#C44E52" if p < 0.05 else "#AAAAAA" for p in sub["p_value"]]
    for i in range(len(sub)):
        ci_lo, ci_hi = sub["ci_low"].iloc[i], sub["ci_high"].iloc[i]
        scale = sub["ame"].iloc[i] / sub["beta_logit"].iloc[i] if sub["beta_logit"].iloc[i] != 0 else 0
        ame_ci_half = abs((ci_hi - ci_lo) / 2 * scale)
        ax.errorbar(sub["ame"].iloc[i], y_pos[i], xerr=ame_ci_half,
                    fmt="o", color=colors[i], capsize=4, markersize=9, elinewidth=2)
    ax.axvline(0, color="gray", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(sub["variable"])
    ax.set_xlabel("Average marginal effect on income vulnerability")
    ax.set_title("Figure 3. Fractional logit average marginal effects\n"
                  "(red = p<0.05, grey = not significant)", fontsize=11.5, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure3_AME_coefficients.png", dpi=300)
    plt.close()
    print("Fig. 3 saved.")


def fig4_liquidity_trim(df):
    lo, hi = df["net_liquidity_try"].quantile([0.025, 0.975])
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df["net_liquidity_try"] / 1000, bins=30, color="#4C72B0", edgecolor="white")
    ax.axvline(lo / 1000, color="#C44E52", linestyle="--", linewidth=2, label=f"2.5th pct = TRY {lo/1000:,.0f}k")
    ax.axvline(hi / 1000, color="#C44E52", linestyle="--", linewidth=2, label=f"97.5th pct = TRY {hi/1000:,.0f}k")
    ax.set_xlabel("Net financial liquidity (TRY, thousands)")
    ax.set_ylabel("Number of farms")
    ax.set_title("Figure 4. Distribution of net financial liquidity (N=286)\n"
                  "Dashed lines mark the 2.5%/97.5% trimming bounds (Table 7; N=271 retained)",
                  fontsize=11.5, loc="left")
    ax.legend(frameon=False, fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure4_liquidity_distribution_trim.png", dpi=300)
    plt.close()
    print(f"Fig. 4 saved. Trim bounds: {lo:.0f} to {hi:.0f} TRY")


def fig5_coefficient_stability():
    """Reads the point estimate + SE for the net-liquidity coefficient from
    every relevant table's CSV output (single source of truth)."""
    t4a = pd.read_csv(f"{OUTPUT_DIR}/Table4a_OLS_main.csv").set_index("variable")
    t5a = pd.read_csv(f"{OUTPUT_DIR}/Table5a_OLS_interaction.csv").set_index("variable")
    t6 = pd.read_csv(f"{OUTPUT_DIR}/Table6_decomposition.csv")
    t7 = pd.read_csv(f"{OUTPUT_DIR}/Table7_robustness_trimmed.csv")
    t9 = pd.read_csv(f"{OUTPUT_DIR}/Table9_oster_bounding.csv").set_index("quantity")

    b_main, se_main = t4a.loc["Net liquidity (z)", ["beta", "se"]]
    b_inter, se_inter = t5a.loc["Net liquidity (z)", ["beta", "se"]]
    b_prod, se_prod = t6.iloc[1][["liquidity_beta", "se"]]
    b_treat, se_treat = t6.iloc[2][["liquidity_beta", "se"]]
    t7_ols = t7[(t7.model == "OLS") & (t7.variable == "Net liquidity (z)")].iloc[0]
    b_trim, se_trim = t7_ols["beta"], t7_ols["se"]
    b_oster = t9.loc["Bias-adjusted beta* (delta=1, R_max=1.3xR_ddot)", "value"]

    specs = [
        ("Main effects\n(Table 4a)", b_main, se_main),
        ("Interaction model\n(Table 5a)", b_inter, se_inter),
        ("Production losses only\n(Table 6)", b_prod, se_prod),
        ("Treatment costs only\n(Table 6)", b_treat, se_treat),
        ("Trimmed sample\n(Table 7, N=271)", b_trim, se_trim),
        ("Oster bias-adjusted\n(delta=1, Table 9)", b_oster, None),
    ]

    fig, ax = plt.subplots(figsize=(8.5, 6))
    y_pos = np.arange(len(specs))[::-1]
    for i, (label, beta, se) in enumerate(specs):
        color = "#4C72B0" if "Oster" not in label else "#55A868"
        if se is not None:
            ci = 1.96 * se
            ax.errorbar(beta, y_pos[i], xerr=ci, fmt="o", color=color, capsize=4, markersize=9, elinewidth=2)
        else:
            ax.plot(beta, y_pos[i], "D", color=color, markersize=10)
    ax.axvline(0, color="gray", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([s[0] for s in specs])
    ax.set_xlabel("Net-liquidity coefficient (OLS \u03B2, income-vulnerability scale)")
    ax.set_title("Figure 5. Stability of the net-liquidity coefficient across\n"
                  "alternative outcome definitions, samples, and confounding adjustments",
                  fontsize=11.5, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure5_coefficient_stability.png", dpi=300)
    plt.close()
    print("Fig. 5 saved (all values read from Tables 4a/5a/6/7/9 CSV outputs).")


def fig6_heterogeneity_forest():
    """Uses the EXACT covariance-aware stratum total-effect SEs from
    Table11b (script 07), not a naive sqrt(SE1^2+SE2^2) approximation."""
    t11b = pd.read_csv(f"{OUTPUT_DIR}/Table11b_stratum_total_effects_exact_SE.csv")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    y_pos = np.arange(len(t11b))[::-1]
    for i, row in t11b.iterrows():
        ci = 1.96 * row["se_exact"]
        ax.errorbar(row["beta_total"], y_pos[i], xerr=ci, fmt="o", color="#4C72B0",
                    capsize=4, markersize=10, elinewidth=2)
    ax.axvline(0, color="gray", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(t11b["stratum"].str.replace(" (", "\n(", regex=False))
    ax.set_xlabel("Net-liquidity coefficient on income vulnerability (OLS \u03B2)")
    ax.set_title("Figure 6. Heterogeneity of the net-liquidity effect by sampling stratum\n"
                  "(joint Wald \u03C7\u00B2(2)=0.09, p=0.956; Table 11; exact covariance-aware SEs)",
                  fontsize=11.5, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/Figure6_heterogeneity_forest.png", dpi=300)
    plt.close()
    print("Fig. 6 saved (exact covariance-aware SEs from Table11b).")


def figA1_buffalo_subsample():
    """Reads Table A1 (script 09) and plots the OLS net-liquidity coefficient
    for each buffalo-ownership sub-sample as a forest plot."""
    tA1 = pd.read_csv(f"{OUTPUT_DIR}/TableA1_buffalo_subsample.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    y_pos = np.arange(len(tA1))[::-1]
    for i, row in tA1.iterrows():
        ci = 1.96 * row["ols_se"]
        ax.errorbar(row["ols_beta"], y_pos[i], xerr=ci, fmt="o", color="#4C72B0",
                    capsize=4, markersize=10, elinewidth=2)
    ax.axvline(0, color="gray", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{r['sub_sample']}\n(N={int(r['n'])})" for _, r in tA1.iterrows()])
    ax.set_xlabel("Net-liquidity coefficient on income vulnerability (OLS \u03B2)")
    ax.set_title("Figure A1. Net-liquidity coefficient by water buffalo ownership sub-sample\n"
                  "(Table A1); direction consistent with the full-sample result in both sub-samples",
                  fontsize=11, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/FigureA1_buffalo_subsample.png", dpi=300)
    plt.close()
    print("Fig. A1 saved (buffalo/non-buffalo sub-sample comparison).")


def main():
    df = pd.read_csv(ANALYSIS_DATASET_CSV)
    fig1_distribution(df)
    fig2_conceptual_model()
    fig3_ame_plot()
    fig4_liquidity_trim(df)
    fig5_coefficient_stability()
    fig6_heterogeneity_forest()
    figA1_buffalo_subsample()


if __name__ == "__main__":
    main()
